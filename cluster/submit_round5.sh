#!/bin/bash
# Round 5 (Dec 2026): materialization (ijoin/materialize.py) and repeated sampling (ijoin/repeat.py).
# Predictions: PREDICTIONS_round5.md (commit it before submitting). Submits Slurm jobs only.
# Run on the login node from the idea1 folder after copying the new files:
#     bash cluster/submit_round5.sh
# Four jobs run one after another, so two large model downloads never share the 100 GB scratch quota.
set -euo pipefail
S=${SCR:-/scratch/$USER/ijoin}/results
for f in data/materialize/materialize.jsonl data/repeat/abal_x5.jsonl ijoin/materialize.py ijoin/repeat.py; do
  test -f "$f" || { echo "missing $f: copy it from the laptop first"; exit 1; }
done
grep -q '"cot_t07"' config/local.json || { echo "config/local.json is old (no cot_t07 mode): copy it first"; exit 1; }
NONREAS="Qwen/Qwen2.5-72B-Instruct-AWQ,microsoft/phi-4,casperhansen/llama-3.3-70b-instruct-awq,RedHatAI/gemma-3-27b-it-quantized.w4a16"
REAS="Qwen/Qwen3-32B-AWQ,microsoft/Phi-4-reasoning"
J1=$(INSTANCES=data/materialize/materialize.jsonl OUT=$S/materialize MODES=cot MODELS="$NONREAS" \
     sbatch --parsable cluster/pilot.slurm)
J2=$(INSTANCES=data/materialize/materialize.jsonl OUT=$S/materialize MODES=cot MODELS="$REAS" \
     sbatch --parsable --dependency=afterany:$J1 cluster/pilot.slurm)
J3=$(INSTANCES=data/repeat/abal_x5.jsonl OUT=$S/repeat MODES=cot_t07 \
     MODELS="Qwen/Qwen2.5-72B-Instruct-AWQ,casperhansen/llama-3.3-70b-instruct-awq" \
     sbatch --parsable --dependency=afterany:$J2 cluster/pilot.slurm)
J4=$(INSTANCES=data/repeat/abal_x5.jsonl OUT=$S/repeat MODES=cot MODELS="$REAS" \
     sbatch --parsable --dependency=afterany:$J3 cluster/pilot.slurm)
echo "materialization: $J1 -> $J2   repeated sampling: $J3 -> $J4"
squeue -u "$USER"

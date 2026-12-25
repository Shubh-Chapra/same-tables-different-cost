#!/bin/bash
# Plan steering (ijoin/steer.py; predictions in PREDICTIONS_steer.md). Submits Slurm jobs only.
# Run on the login node from the idea1 folder, after `git pull` (needs data/steer/steer.jsonl and the
# hint-aware ijoin/prompts.py):
#     bash cluster/submit_steer.sh
# The two jobs run one after the other so that two large downloads never share the 100 GB scratch quota.
set -euo pipefail
S=${SCR:-/scratch/$USER/ijoin}/results
test -f data/steer/steer.jsonl || { echo "data/steer/steer.jsonl missing: git pull first"; exit 1; }
grep -q 'inst.get("hint")' ijoin/prompts.py || { echo "ijoin/prompts.py is old: git pull first"; exit 1; }
J1=$(INSTANCES=data/steer/steer.jsonl OUT=$S/steer MODES=cot \
     MODELS="Qwen/Qwen2.5-72B-Instruct-AWQ,microsoft/phi-4,casperhansen/llama-3.3-70b-instruct-awq,RedHatAI/gemma-3-27b-it-quantized.w4a16" \
     sbatch --parsable cluster/pilot.slurm)
J2=$(INSTANCES=data/steer/steer.jsonl OUT=$S/steer MODES=cot \
     MODELS="Qwen/Qwen3-32B-AWQ,microsoft/Phi-4-reasoning" \
     sbatch --parsable --dependency=afterany:$J1 cluster/pilot.slurm)
echo "steering, non-reasoning models: $J1   reasoning models: $J2"
squeue -u "$USER"

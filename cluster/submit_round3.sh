#!/bin/bash
# Round 3 (Nov 2026): model breadth, capped thinking (3,000 tokens; school set), the generality
# sets (SUM queries, 4-table star) and the BIRD real-data check. Submits Slurm jobs only.
# Run on the login node from the idea1 folder:
#     bash cluster/submit_round3.sh              # everything
#     bash cluster/submit_round3.sh --skip-15    # breadth + capped-thinking jobs already submitted
# Outputs go to scratch (the shared the home disk disk was full in Nov 2026).
set -euo pipefail
S=${SCR:-/scratch/$USER/ijoin}/results
mkdir -p "$S/budget"
DEP=""
if [ "${1:-}" != "--skip-15" ]; then
  J1=$(INSTANCES=data/balance/balance_all.jsonl OUT=$S/balance_new \
       MODELS="casperhansen/llama-3.3-70b-instruct-awq,mistralai/Mistral-Small-24B-Instruct-2501,RedHatAI/gemma-3-27b-it-quantized.w4a16" \
       sbatch --parsable cluster/pilot.slurm)
  [ -f "$S/budget/microsoft__Phi-4-reasoning.jsonl" ] || cp results/budget/microsoft__Phi-4-reasoning.jsonl "$S/budget/"
  J2=$(INSTANCES=data/balance/balance_all.jsonl OUT=$S/budget \
       MODELS="Qwen/Qwen3-32B-AWQ,microsoft/Phi-4-reasoning" MODES=b3000 sbatch --parsable cluster/pilot.slurm)
  J3=$(INSTANCES=data/school/school_all.jsonl OUT=$S/budget_school \
       MODELS="Qwen/Qwen3-32B-AWQ,microsoft/Phi-4-reasoning" MODES=b2000,b3000,b4000 \
       sbatch --parsable --dependency=afterany:$J2 cluster/pilot.slurm)
  echo "breadth: $J1   capped thinking: $J2 -> $J3"
  DEP="--dependency=afterany:$J3"
fi
J4=$(INSTANCES=data/ext/ext_all.jsonl OUT=$S/ext \
     MODELS="Qwen/Qwen2.5-72B-Instruct-AWQ,Qwen/Qwen3-32B-AWQ,microsoft/Phi-4-reasoning" MODES=direct,cot \
     sbatch --parsable $DEP cluster/pilot.slurm)
J5=$(INSTANCES=data/bird/bird.jsonl OUT=$S/bird \
     MODELS="Qwen/Qwen2.5-14B-Instruct,microsoft/phi-4,Qwen/Qwen2.5-72B-Instruct-AWQ,Qwen/Qwen3-32B-AWQ,microsoft/Phi-4-reasoning" \
     MODES=direct,cot sbatch --parsable --dependency=afterany:$J4 cluster/pilot.slurm)
echo "generality sets (SUM, star): $J4   BIRD: $J5"
squeue -u "$USER"

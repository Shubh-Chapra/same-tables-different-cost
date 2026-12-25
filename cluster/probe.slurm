#!/bin/bash
# Probing (ijoin/probe.py): hidden states of small open models on the pilot and A-balanced pairs,
# linear probes for row membership, direct answers on the probing prompt. No vLLM; plain transformers.
# Submit from $BASE/idea1, after the round-3 jobs (scratch quota):
#   sbatch --dependency=afterany:<last job>  cluster/probe.slurm
#   smoke test (3 pairs, one model):  LIMIT=3 MODELS=Qwen/Qwen2.5-7B-Instruct sbatch --partition=gpu-short --time=01:00:00 cluster/probe.slurm
#SBATCH --job-name=ijoin-probe
#SBATCH --partition=gpu-1day
#SBATCH --gres=gpu:a100-80gb:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=12:00:00
#SBATCH --output=logs/probe_%j.out

set -euo pipefail
BASE=${BASE:-$HOME/ijoin}
SCR=${SCR:-/scratch/$USER/ijoin}
cd "$BASE/idea1"
module load miniconda/default
set +u
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate "$BASE/conda-env"
set -u
mkdir -p "$SCR/hf_cache" "$SCR/cache" logs
export HF_HOME="$SCR/hf_cache" HF_HUB_DISABLE_XET=1 XDG_CACHE_HOME="$SCR/cache"
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 TOKENIZERS_PARALLELISM=false RAYON_NUM_THREADS=4
# same as pilot.slurm: the default virtual-memory cap makes safetensors' mmap fail (MemoryError, os error 12)
ulimit -v unlimited 2>/dev/null || echo "note: cannot lift virtual memory limit"
echo "limits: virtual_mem=$(ulimit -v)"
if [ -z "${CUDA_VISIBLE_DEVICES:-}" ] && [ -n "${SLURM_JOB_GPUS:-}" ]; then
  export CUDA_VISIBLE_DEVICES="$SLURM_JOB_GPUS"
fi
python -c "import torch, transformers; assert torch.cuda.is_available(); print('torch', torch.__version__, 'transformers', transformers.__version__, torch.cuda.get_device_name(0))"

MODELS=${MODELS:-"Qwen/Qwen2.5-7B-Instruct,Qwen/Qwen2.5-14B-Instruct"}
LIMIT=${LIMIT:-0}
OUT=${OUT:-$SCR/results/probe}
for M in ${MODELS//,/ }; do
  NAME=${M//\//__}
  echo "=== $M ==="
  python -m ijoin.probe run --model "$M" --out "$OUT/$NAME" --limit "$LIMIT" || echo "!! $M failed"
  if [ -z "${KEEP:-}" ]; then
    rm -r -- "$HF_HOME/hub/models--${M//\//--}" 2>/dev/null && echo "deleted weights of $M" || true
  fi
done

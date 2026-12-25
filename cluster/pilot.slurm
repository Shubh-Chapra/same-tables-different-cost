#!/bin/bash
# Phase 0 pilot on open-weight models. Submit from $BASE/idea1:
#   all six models, one after another:  sbatch cluster/pilot.slurm
#   two-table control on chosen models:
#     INSTANCES=data/pilot_control/instances.jsonl OUT=results/control MODELS="Qwen/Qwen3-32B" sbatch cluster/pilot.slurm
#   smoke test, 3 pairs on one model:   sbatch --partition=gpu-short --time=01:00:00 --mem=32G --export=ALL,LIMIT=3,MODELS=Qwen/Qwen2.5-14B-Instruct cluster/pilot.slurm
# Each model is downloaded to scratch, run, then deleted (the account's scratch quota fits
# one model at a time). Run ONE pilot job at a time for the same reason.
#SBATCH --job-name=ijoin-pilot
#SBATCH --partition=gpu-1day
#SBATCH --gres=gpu:a100-80gb:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=1-00:00:00
#SBATCH --output=logs/pilot_%j.out

set -euo pipefail
BASE=${BASE:-$HOME/ijoin}           # code, env, results (home quota is nearly full)
SCR=${SCR:-/scratch/$USER/ijoin}             # model weights and caches
cd "$BASE/idea1"
module load miniconda/default
set +u   # the cluster's conda (de)activate hooks use unset variables
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate "$BASE/conda-env"
set -u
mkdir -p "$SCR/hf_cache" "$SCR/cache"
export HF_HOME="$SCR/hf_cache"
export HF_HUB_DISABLE_XET=1                        # the xet downloader ran out of memory here
export XDG_CACHE_HOME="$SCR/cache"                 # keep vLLM/torch/triton caches off the full home quota
export VLLM_CACHE_ROOT="$SCR/cache/vllm"
export TRITON_CACHE_DIR="$SCR/cache/triton"
export TORCHINDUCTOR_CACHE_DIR="$SCR/cache/inductor"
export VLLM_NO_USAGE_STATS=1

# Jobs here hit per-job limits on threads / virtual memory (OpenBLAS could not start its 16
# threads, so vLLM's model check crashed). Keep CPU thread pools small (the GPU does the
# work) and lift the virtual-memory cap if the cluster allows it.
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export TOKENIZERS_PARALLELISM=false RAYON_NUM_THREADS=4
ulimit -v unlimited 2>/dev/null || echo "note: cannot lift virtual memory limit"
ulimit -u unlimited 2>/dev/null || ulimit -u "$(ulimit -Hu)" 2>/dev/null || true
CG=$(awk -F: '/pids|^0::/{print $3; exit}' /proc/self/cgroup)
echo "limits: virtual_mem=$(ulimit -v) max_user_procs=$(ulimit -u) stack=$(ulimit -s) \
pids.max=$(cat /sys/fs/cgroup${CG}/pids.max /sys/fs/cgroup/pids${CG}/pids.max 2>/dev/null | head -1) \
pids.current=$(cat /sys/fs/cgroup${CG}/pids.current /sys/fs/cgroup/pids${CG}/pids.current 2>/dev/null | head -1)"

# This cluster shows every GPU on the node to every job, so pin to the GPUs Slurm gave us.
if [ -z "${CUDA_VISIBLE_DEVICES:-}" ] && [ -n "${SLURM_JOB_GPUS:-}" ]; then
  export CUDA_VISIBLE_DEVICES="$SLURM_JOB_GPUS"
fi
echo "node=$(hostname) SLURM_JOB_GPUS=${SLURM_JOB_GPUS:-unset} CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-unset}"
# nvidia-smi is replaced by a "GPU ACCESS RESTRICTED" notice on some nodes , so
# never let it stop the job; check the GPU through torch instead.
nvidia-smi --query-gpu=index,name,memory.used,memory.total --format=csv 2>/dev/null | grep -i a100 || true
python -c "import torch; assert torch.cuda.is_available(), 'no GPU'; print('torch sees', torch.cuda.device_count(), 'GPU(s):', torch.cuda.get_device_name(0))"
df -h "$SCR" | tail -1
LIMIT=${LIMIT:-0}
INSTANCES=${INSTANCES:-data/pilot/instances.jsonl}   # control set: data/pilot_control/instances.jsonl
if [ -z "${OUT:-}" ]; then                            # an OUT you set yourself is used as given
  OUT=results/local
  [ "$LIMIT" != "0" ] && OUT=results/local_smoke
fi

python cluster/serve_and_run.py --config config/local.json --instances "$INSTANCES" --out-dir "$OUT" --limit-pairs "$LIMIT" ${MODELS:+--models "$MODELS"} ${KEEP:+--keep-weights} ${MODES:+--modes "$MODES"} ${VARIANT:+--prompt-variant "$VARIANT"}
case "$INSTANCES" in
  *bird*) python -m ijoin.bird_analyze --instances "$INSTANCES" --responses "$OUT/*.jsonl" --outdir "$OUT" ;;
  *steer*) python -m ijoin.steer analyze --instances "$INSTANCES" --responses "$OUT/*.jsonl" --outdir "$OUT" --boot 200 ;;
  *materialize*) python -m ijoin.materialize analyze --instances "$INSTANCES" --responses "$OUT/*.jsonl" --outdir "$OUT" --boot 200 || true ;;
  *repeat*) python -m ijoin.repeat analyze --instances "$INSTANCES" --responses "$OUT/*.jsonl" --outdir "$OUT" --boot 200 || true ;;
  *)      python -m ijoin.analyze --instances "$INSTANCES" --responses "$OUT/*.jsonl" --outdir "$OUT" ;;
esac

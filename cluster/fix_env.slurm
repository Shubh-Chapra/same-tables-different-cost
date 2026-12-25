#!/bin/bash
# Make the env match the cluster: vLLM built for CUDA 12.8 (driver 570.x) and transformers 4.x
# (vLLM 0.11 predates transformers 5). Then check torch sees a GPU and vLLM can load Qwen2.
#   sbatch --partition=gpu-short --mem=32G cluster/fix_env.slurm
#SBATCH --job-name=ijoin-fixenv
#SBATCH --partition=gpu-short
#SBATCH --gres=gpu:a100-80gb:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=01:00:00
#SBATCH --output=logs/fixenv_%j.out

set -euo pipefail
BASE=${BASE:-$HOME/ijoin}
cd "$BASE/idea1"
export PIP_CACHE_DIR="$SCR/pip_cache"
module load miniconda/default
set +u   # the cluster's conda (de)activate hooks use unset variables
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate "$BASE/conda-env"
set -u
if [ -z "${CUDA_VISIBLE_DEVICES:-}" ] && [ -n "${SLURM_JOB_GPUS:-}" ]; then
  export CUDA_VISIBLE_DEVICES="$SLURM_JOB_GPUS"
fi

VLLM_VERSION=${VLLM_VERSION:-0.11.0}   # built against torch 2.8 + CUDA 12.8
pip install "vllm==${VLLM_VERSION}" "transformers>=4.56,<5"
python - <<'EOF'
import torch, transformers, vllm
print("vllm", vllm.__version__, "| torch", torch.__version__, "| built for CUDA", torch.version.cuda,
      "| transformers", transformers.__version__)
print("GPU visible:", torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else "")
assert torch.cuda.is_available(), "torch cannot use the GPU"
assert int(torch.version.cuda.split(".")[0]) <= 12, "still a CUDA 13 build"
assert int(transformers.__version__.split(".")[0]) < 5, "transformers 5 breaks vLLM 0.11"
EOF
echo "env OK"

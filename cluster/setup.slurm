#!/bin/bash
# One-time setup as a CPU job: private Python 3.12 env with vLLM, inside
# $BASE (nothing in the shared conda base or system).
# Model weights are NOT downloaded here: pilot.slurm downloads each model to scratch, runs it
# and deletes it, because the account's disk quotas cannot hold all models at once.
#   cd $BASE/idea1 && sbatch cluster/setup.slurm
#SBATCH --job-name=ijoin-setup
#SBATCH --partition=cpu-short
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --time=02:00:00
#SBATCH --output=logs/setup_%j.out

set -euo pipefail
BASE=${BASE:-$HOME/ijoin}
SCR=${SCR:-/scratch/$USER/ijoin}
cd "$BASE/idea1"
mkdir -p "$SCR"
export CONDA_PKGS_DIRS="$SCR/conda_pkgs"     # download caches on scratch, not the full home quota
export PIP_CACHE_DIR="$SCR/pip_cache"

module load miniconda/default
set +u   # the cluster's conda (de)activate hooks use unset variables
source "$(conda info --base)/etc/profile.d/conda.sh"
[ -d "$BASE/conda-env" ] || conda create -y -p "$BASE/conda-env" python=3.12
conda activate "$BASE/conda-env"
set -u
pip install --upgrade pip
# The driver here is 570.x (CUDA <= 12.8); newer vLLM releases ship CUDA 13 builds, so pin.
pip install "vllm==${VLLM_VERSION:-0.11.0}" "transformers>=4.56,<5"   # vLLM 0.11 predates transformers 5
pip install -r requirements.txt
python -c "import vllm, torch; print('vllm', vllm.__version__, 'torch', torch.__version__)"
rm -rf "$SCR/conda_pkgs" "$SCR/pip_cache"
echo "setup done"

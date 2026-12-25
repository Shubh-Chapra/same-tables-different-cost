#!/bin/bash
# 1-minute job: which GPU a job gets and whether compute nodes reach the internet.
#   sbatch cluster/gpu_probe.slurm   -> logs/probe_<id>.out
#SBATCH --job-name=ijoin-probe
#SBATCH --partition=gpu-short
#SBATCH --gres=gpu:a100-80gb:1
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=00:05:00
#SBATCH --output=logs/probe_%j.out

hostname
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
curl -sI --max-time 15 https://huggingface.co | head -1 || echo "no internet on compute node"
curl -sI --max-time 15 https://pypi.org | head -1 || echo "no pypi on compute node"

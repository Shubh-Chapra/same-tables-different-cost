# Running open-weight models on a Slurm cluster

The open-weight results were produced on a Slurm cluster with NVIDIA A100 80 GB GPUs (at most two per job),
vLLM 0.11 and Python 3.12. Set two paths before submitting (defaults shown):

```bash
export BASE=$HOME/ijoin            # this repository is cloned to $BASE/idea1; conda env and logs live here
export SCR=/scratch/$USER/ijoin    # model weights and caches (one model at a time)
```

```bash
cd $BASE/idea1 && mkdir -p logs
sbatch cluster/gpu_probe.slurm                       # check GPUs and internet access on compute nodes
sbatch cluster/setup.slurm                           # one-time: private conda env with vLLM
# smoke test: 3 pairs, one model
sbatch --export=ALL,LIMIT=3,MODELS=Qwen/Qwen2.5-14B-Instruct cluster/pilot.slurm
# a set: INSTANCES, OUT, MODELS, MODES select what runs
INSTANCES=data/balance/balance_all.jsonl OUT=results/balance MODELS="Qwen/Qwen3-32B-AWQ" MODES=cot \
    sbatch cluster/pilot.slurm
sbatch --gres=gpu:a100-80gb:2 cluster/pilot.slurm   # 70B-class models need two GPUs
```

`pilot.slurm` downloads each model to `$SCR`, serves it with vLLM (`serve_and_run.py`), runs `ijoin.run` against
it and deletes the weights afterwards. Re-submitting resumes: finished responses are skipped. The
`submit_*.sh` scripts chain the jobs of each later round (`submit_round3.sh`: new model families, capped
thinking, SUM/star, BIRD; `submit_steer.sh`: plan steering; `submit_round5.sh`: materialization and
repeated sampling) and write to `$SCR/results`. `probe.slurm` runs the probing study.

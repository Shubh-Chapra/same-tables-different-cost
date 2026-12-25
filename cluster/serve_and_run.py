"""Inside a Slurm job: for each model in the config that fits the job's GPUs, download it
(into $HF_HOME), start a vLLM server on this node, run the pilot against it, stop the server
and delete the weights again (disk quota is tight; pass --keep-weights to keep them).
Each model writes its own file <out-dir>/<model>.jsonl, so several jobs can run at once.
Server logs go to logs/vllm_<model>.log.

    python cluster/serve_and_run.py --config config/local.json --out-dir results/local
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


def wait_ready(port, proc, timeout=2400):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if proc.poll() is not None:
            return False
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/models", timeout=5)
            return True
        except Exception:
            time.sleep(10)
    return False


WEIGHT_FILES = ["*.json", "*.safetensors", "*.model", "*.txt", "*.jinja", "*.tiktoken"]


def model_cache_dir(model_id: str) -> Path:
    return Path(os.environ.get("HF_HOME", "~/.cache/huggingface")).expanduser() / "hub" / f"models--{model_id.replace('/', '--')}"


def download(model_id: str, attempts: int = 5) -> bool:
    """Download with retries; a dropped connection resumes from the partial file."""
    from huggingface_hub import snapshot_download
    print(f"downloading {model_id} -> {model_cache_dir(model_id)}", flush=True)
    t0 = time.time()
    for attempt in range(1, attempts + 1):
        try:
            # gpt-oss repos also hold duplicate weights in original/ and metal/ (~2x the size);
            # Mistral repos duplicate them as consolidated.safetensors (vLLM uses the sharded HF files)
            snapshot_download(model_id, max_workers=4, allow_patterns=WEIGHT_FILES,
                              ignore_patterns=["original/*", "metal/*", "consolidated*"])
            print(f"downloaded in {(time.time() - t0) / 60:.1f} min", flush=True)
            return True
        except Exception as e:  # quota, network
            print(f"!! download attempt {attempt}/{attempts} of {model_id} failed: {type(e).__name__}: {str(e)[:200]}", flush=True)
            time.sleep(30 * attempt)
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config/local.json")
    ap.add_argument("--instances", default="data/pilot/instances.jsonl")
    ap.add_argument("--out-dir", default="results/local")
    ap.add_argument("--models", default="", help="comma list; default all in config that fit the job's GPUs")
    ap.add_argument("--limit-pairs", type=int, default=0)
    ap.add_argument("--modes", default="", help="comma list: direct,cot (default: both)")
    ap.add_argument("--prompt-variant", default="full", choices=["full", "no-tables"])
    ap.add_argument("--workers", type=int, default=32, help="concurrent requests (vLLM batches them)")
    ap.add_argument("--port", type=int, default=20000 + int(os.environ.get("SLURM_JOB_ID", "0")) % 10000,
                    help="unique per job, so jobs sharing a node never collide")
    ap.add_argument("--gpu-mem", default="0.92")
    ap.add_argument("--keep-weights", action="store_true", help="do not delete model weights after the run")
    args = ap.parse_args()

    cfg = json.loads(Path(args.config).read_text())
    wanted = set(filter(None, args.models.split(",")))
    visible = [g for g in os.environ.get("CUDA_VISIBLE_DEVICES", "").split(",") if g]
    n_gpu = len(visible) or int(os.environ.get("SLURM_GPUS_ON_NODE", "1"))
    print(f"GPUs for this job: {n_gpu} (CUDA_VISIBLE_DEVICES={visible or 'unset'})", flush=True)
    Path("logs").mkdir(exist_ok=True)
    Path(args.out_dir).mkdir(parents=True, exist_ok=True)
    failed, skipped = [], []

    for m in cfg["models"]:
        if wanted and m["id"] not in wanted:
            continue
        tp = m.get("gpus", 1)
        if tp > n_gpu:
            skipped.append(m["id"])
            continue
        if not wanted and tp < n_gpu:
            skipped.append(m["id"])  # a 2-GPU job runs only 2-GPU models unless named explicitly
            continue
        name = m["id"].replace("/", "__")
        log = Path("logs") / f"vllm_{name}.log"
        if not download(m["id"]):
            failed.append(m["id"])
            if not args.keep_weights:
                shutil.rmtree(model_cache_dir(m["id"]), ignore_errors=True)
            continue
        cmd = ["vllm", "serve", m["id"], "--port", str(args.port), "--host", "127.0.0.1",
               "--served-model-name", m["id"], "--max-model-len", str(m["max_model_len"]),
               "--gpu-memory-utilization", args.gpu_mem, "--tensor-parallel-size", str(tp), *m.get("serve", [])]
        print(f"\n=== {m['id']} (tp={tp}) ===\n$ {' '.join(cmd)}\n(server log: {log})", flush=True)
        with log.open("w") as fh:
            server = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT)
        try:
            if not wait_ready(args.port, server):
                print(f"!! server for {m['id']} did not start; see {log}", flush=True)
                failed.append(m["id"])
                continue
            run = [sys.executable, "-m", "ijoin.run", "--config", args.config, "--instances", args.instances,
                   "--out", str(Path(args.out_dir) / f"{name}.jsonl"), "--models", m["id"],
                   "--base-url", f"http://127.0.0.1:{args.port}/v1", "--workers", str(args.workers),
                   "--prompt-variant", args.prompt_variant]
            if args.modes:
                run += ["--modes", args.modes]
            if args.limit_pairs:
                run += ["--limit-pairs", str(args.limit_pairs)]
            if subprocess.call(run) != 0:
                failed.append(m["id"])
        finally:
            server.terminate()
            try:
                server.wait(timeout=120)
            except subprocess.TimeoutExpired:
                server.kill()
            time.sleep(15)  # let the GPU memory free before the next model
            if not args.keep_weights:
                shutil.rmtree(model_cache_dir(m["id"]), ignore_errors=True)
                print(f"deleted weights of {m['id']}", flush=True)

    print(f"\ndone. skipped (wrong GPU count for this job): {skipped or 'none'}; failed: {failed or 'none'}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

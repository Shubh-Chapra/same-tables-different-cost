"""Repeated sampling: five samples per prompt on the A-balanced pairs, to check that single-sample estimates
are not driven by sampling noise.

Every A-balanced instance (data/balance/balance_all.jsonl) is copied five times (identical prompts, ids
<id>-r1 ... <id>-r5). Reasoning models use their usual sampled modes (Qwen3-32B thinking, temperature 0.6;
Phi-4-reasoning, 0.8); greedy non-reasoning models would repeat the same answer, so they are sampled at
temperature 0.7 (mode `cot_t07` in config/local.json), which also checks robustness to decoding.
Predictions are in PREDICTIONS_round5.md.

    python -m ijoin.repeat build            # -> data/repeat/abal_x5.jsonl (1,500 instances)
    python -m ijoin.repeat analyze --responses "results/repeat/*.jsonl"
"""
from __future__ import annotations

import argparse
import glob
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from .run import load_jsonl

K = 5


def build(args):
    src = [r for r in load_jsonl(args.instances) if r["pair_type"] == "A-balanced"]
    out = []
    for inst in src:
        for k in range(1, K + 1):
            s = dict(inst)
            s["instance_id"] = f"{inst['instance_id']}-r{k}"
            s["orig_instance_id"] = inst["instance_id"]
            s["sample"] = k
            out.append(s)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        for s in out:
            f.write(json.dumps(s) + "\n")
    print(f"wrote {len(out)} instances ({len(src)} A-balanced instances x {K}) -> {args.out}")


def _responses(patterns):
    rows = [r for pat in patterns for p in sorted(glob.glob(pat)) for r in load_jsonl(p)]
    d = pd.DataFrame(rows)
    d["ok"] = d["error"].isna() if "error" in d else True
    d = d.sort_values(["ok", "timestamp"]).groupby(["model", "mode", "instance_id"]).tail(1)
    return d[d["ok"]]


def load(instances, responses):
    inst = pd.DataFrame(load_jsonl(instances))
    keep = ["instance_id", "orig_instance_id", "pair_id", "twin", "sample", "M_min"]
    d = _responses([responses])
    d = d.drop(columns=[c for c in keep if c in d and c != "instance_id"]).merge(inst[keep], on="instance_id")
    d["y"] = d["correct"].astype(int)
    d["cell"] = d["model"].str.split("/").str[-1] + " | " + d["mode"]
    d["l_mmin"] = np.log2(d["M_min"].astype(float))
    return d


def clogit(d, n_boot=1000, seed=0):
    """Within (pair x cell x sample): the k-th sample of the low twin against the k-th of the high twin."""
    from statsmodels.discrete.conditional_models import ConditionalLogit

    def fit(x):
        g = x["pair_id"] + "|" + x["cell"] + "|" + x["sample"].astype(str)
        keep = x.groupby(g)["y"].transform("nunique") > 1
        x, g = x[keep], g[keep]
        res = ConditionalLogit(x["y"].to_numpy(), x[["l_mmin"]].to_numpy(), groups=pd.factorize(g)[0]).fit(disp=False)
        return float(np.asarray(res.params)[0]), int(pd.Series(g).nunique())

    b, n = fit(d)
    rng = np.random.default_rng(seed)
    pairs = d["pair_id"].unique()
    by = {k: v for k, v in d.groupby("pair_id")}
    boot = []
    for _ in range(n_boot):
        pick = rng.choice(pairs, size=len(pairs), replace=True)
        x = pd.concat([by[k].assign(pair_id=by[k]["pair_id"] + f"#{i}") for i, k in enumerate(pick)])
        try:
            boot.append(fit(x)[0])
        except Exception:
            continue
    boot = np.array(boot)
    lo, hi = np.percentile(boot, [2.5, 97.5]) if len(boot) else (np.nan, np.nan)
    p = max(2 * min((boot >= 0).mean(), (boot <= 0).mean()), 1 / len(boot)) if len(boot) else np.nan
    return {"OR_per_doubling": math.exp(b), "or_ci_lo": math.exp(lo), "or_ci_hi": math.exp(hi), "p_boot": p,
            "informative": n}


def pair_gap(d, n_boot=2000, seed=0):
    """Gap in points between the twins' mean accuracy over samples, bootstrap over pairs."""
    m = d.groupby(["pair_id", "twin"])["y"].mean().unstack("twin").dropna()
    diff = (m["low"] - m["high"]).to_numpy() * 100
    rng = np.random.default_rng(seed)
    bs = diff[rng.integers(0, len(diff), size=(n_boot, len(diff)))].mean(axis=1)
    return {"acc_low": m["low"].mean() * 100, "acc_high": m["high"].mean() * 100, "gap": diff.mean(),
            "gap_ci_lo": np.percentile(bs, 2.5), "gap_ci_hi": np.percentile(bs, 97.5), "pairs": len(diff)}


def single_sample_gaps(models, base=("results/balance/*.jsonl", "results/balance_new/*.jsonl")):
    """The original one-sample A-balanced step-by-step gaps of the same models, for comparison."""
    inst = pd.DataFrame(load_jsonl("data/balance/balance_all.jsonl"))
    inst = inst[inst["pair_type"] == "A-balanced"][["instance_id", "pair_id", "twin"]]
    d = _responses(base)
    d = d[d["model"].isin(models) & (d["mode"] == "cot")].merge(inst, on="instance_id", suffixes=("_r", ""))
    out = {}
    for m, g in d.groupby("model"):
        a = g.groupby("twin")["correct"].mean() * 100
        out[m] = a.get("low", np.nan) - a.get("high", np.nan)
    return out


def analyze(args):
    d = load(args.instances, args.responses)
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    single = single_sample_gaps(d["model"].unique())
    rows = []
    for name, g in [("all cells", d)] + list(d.groupby("cell")):
        r = {"scope": name, **pair_gap(g)}
        r.update(clogit(g, n_boot=args.boot if name == "all cells" else 300))
        if name != "all cells":
            r["single_sample_gap"] = single.get(g["model"].iloc[0], np.nan)
            per = g.groupby("orig_instance_id")["y"].agg(["mean"])
            r["share_instances_unanimous"] = float(((per["mean"] == 0) | (per["mean"] == 1)).mean() * 100)
        rows.append(r)
    t = pd.DataFrame(rows)
    t.to_csv(out / "repeat_summary.csv", index=False)
    lines = ["# Repeated sampling (A-balanced pairs, 5 samples per prompt)", "",
             "gap: low minus high twin in points, mean over samples, 95% CI over pairs. OR: conditional logit "
             "on log2 M_min within pair x cell x sample, CI from resampling whole pairs. single_sample_gap: the "
             "original one-sample step-by-step run of the same model.", "",
             t.to_markdown(index=False, floatfmt=".3g"), ""]
    (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--instances", default="data/balance/balance_all.jsonl")
    b.add_argument("--out", default="data/repeat/abal_x5.jsonl")
    a = sub.add_parser("analyze")
    a.add_argument("--instances", default="data/repeat/abal_x5.jsonl")
    a.add_argument("--responses", default="results/repeat/*.jsonl")
    a.add_argument("--outdir", default="results/repeat")
    a.add_argument("--boot", type=int, default=1000)
    args = ap.parse_args()
    build(args) if args.cmd == "build" else analyze(args)


if __name__ == "__main__":
    main()

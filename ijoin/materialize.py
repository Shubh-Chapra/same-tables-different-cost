"""Materialization: give the model the best plan's intermediate result instead of the raw tables.

For every near-miss instance (data/balance/balance_all.jsonl) two new versions are built; the question and
the gold answer are unchanged and are recomputed by DuckDB:

  pushdown  the orders table keeps only the rows whose customer (or product) passes its filter, for the
            side the best plan starts from (the selection pushed down and joined, as an engine would do);
            customers and products stay complete, so the model still has to check the other filter.
            The orders table then has exactly M_min rows (the best plan's intermediate result).
  random    a size-matched control: the orders table keeps the same number of rows, namely all rows of
            the join result (so the answer is unchanged) plus rows drawn at random from the others.

Comparing pushdown with the full tables (the existing step-by-step runs) asks whether materializing the
small intermediate result helps; comparing it with `random` separates that from merely shortening the
prompt. Predictions are in PREDICTIONS_round5.md.

    python -m ijoin.materialize build        # -> data/materialize/materialize.jsonl (1,200 instances)
    python -m ijoin.materialize analyze --responses "results/materialize/*.jsonl"
"""
from __future__ import annotations

import argparse
import copy
import glob
import json
import math
import random
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

from .groundtruth import analyze as gt_analyze
from .prompts import build_prompt, count_tokens
from .run import load_jsonl

SIDES = ("customers", "products")
KEY = {"customers": "cust_id", "products": "prod_id"}


def best_side(inst: dict) -> str:
    """Side the best plan starts from (end-table first, then orders); ties go to the recorded small side."""
    m = {p["order"][0]: p["M"] for p in inst["plans"] if p["order"][0] in SIDES and p["order"][1] == "orders"}
    lo = min(m.values())
    cands = [s for s in SIDES if m[s] == lo]
    return inst.get("small_side") if inst.get("small_side") in cands else cands[0]


def passing(inst: dict, side: str) -> set:
    t = inst["tables"][side]
    col, val = inst["filters"][side]
    k, c = t["columns"].index(KEY[side]), t["columns"].index(col)
    return {r[k] for r in t["rows"] if r[c] == val}


def _with_orders(inst: dict, rows: list, cond: str, side: str) -> dict:
    s = copy.deepcopy(inst)
    s["tables"]["orders"]["rows"] = rows
    gt = gt_analyze(s)
    if gt["answer"] != inst["answer"]:
        raise ValueError(f"{inst['instance_id']} {cond}: answer changed {inst['answer']} -> {gt['answer']}")
    s.update({k: gt[k] for k in ("subset_sizes", "plans", "M_min", "M_max", "M_surface", "S_min", "S_surface",
                                 "shortcuts", "M_late_min", "M_late_surface")})
    s["instance_id"] = f"{inst['instance_id']}-m{cond[0]}"
    s["orig_instance_id"] = inst["instance_id"]
    s["condition"] = cond
    s["pushdown_side"] = side
    s["orig_M_min"] = inst["M_min"]
    s["n_orders"] = len(rows)
    s["n_tokens"] = count_tokens(build_prompt(s, "cot"))
    return s


def make_versions(inst: dict) -> list[dict]:
    o = inst["tables"]["orders"]
    ci, pi = o["columns"].index("cust_id"), o["columns"].index("prod_id")
    side = best_side(inst)
    pc, pp = passing(inst, "customers"), passing(inst, "products")
    key_i, pass_set = (ci, pc) if side == "customers" else (pi, pp)
    keep_push = [r for r in o["rows"] if r[key_i] in pass_set]
    join_idx = [i for i, r in enumerate(o["rows"]) if r[ci] in pc and r[pi] in pp]
    others = [i for i in range(len(o["rows"])) if i not in set(join_idx)]
    rng = random.Random(zlib.crc32(inst["instance_id"].encode()))
    pick = set(join_idx) | set(rng.sample(others, len(keep_push) - len(join_idx)))
    keep_rand = [r for i, r in enumerate(o["rows"]) if i in pick]  # original row order kept
    return [_with_orders(inst, keep_push, "pushdown", side), _with_orders(inst, keep_rand, "random", side)]


def build(args):
    src = load_jsonl(args.instances)
    out = [v for inst in src for v in make_versions(inst)]
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        for s in out:
            f.write(json.dumps(s) + "\n")
    d = pd.DataFrame(out)
    print(f"wrote {len(out)} instances from {len(src)} -> {args.out}")
    print(d.groupby(["pair_type", "twin", "condition"])[["n_orders", "n_tokens"]].median())


# ---------------------------------------------------------------- analysis

BASE = ["results/balance/*.jsonl", "results/balance_new/*.jsonl"]


def _responses(patterns):
    rows = [r for pat in patterns for p in sorted(glob.glob(pat)) for r in load_jsonl(p)]
    d = pd.DataFrame(rows)
    d["ok"] = d["error"].isna() if "error" in d else True
    d = d.sort_values(["ok", "timestamp"]).groupby(["model", "mode", "instance_id"]).tail(1)
    return d[d["ok"]]


def load(instances, responses, base=BASE):
    inst = pd.DataFrame(load_jsonl(instances))
    new = _responses([responses])
    keep = ["instance_id", "orig_instance_id", "pair_id", "pair_type", "twin", "condition", "n_orders", "n_tokens",
            "orig_M_min"]
    new = new.drop(columns=[c for c in keep if c in new and c != "instance_id"]).merge(inst[keep], on="instance_id")
    orig_ids = set(inst["orig_instance_id"])
    meta = inst.drop_duplicates("orig_instance_id").set_index("orig_instance_id")
    old = _responses(base)
    old = old[old["instance_id"].isin(orig_ids) & (old["mode"] == "cot")
              & old["model"].isin(new["model"].unique())].copy()
    old["orig_instance_id"] = old["instance_id"]
    for c in ("pair_id", "pair_type", "twin", "orig_M_min"):
        old[c] = old["orig_instance_id"].map(meta[c])
    old["condition"] = "full"
    cols = ["model", "mode", "orig_instance_id", "pair_id", "pair_type", "twin", "condition", "correct",
            "completion_tokens", "orig_M_min"]
    df = pd.concat([new[cols], old[cols]], ignore_index=True)
    df["y"] = df["correct"].astype(int)
    df["cell"] = df["model"].str.split("/").str[-1]
    return df


def contrast(df, a, b, n_boot=1000, seed=0):
    """Within (instance x model): odds ratio of a correct answer, condition a vs condition b."""
    from statsmodels.discrete.conditional_models import ConditionalLogit
    d0 = df[df["condition"].isin([a, b])].copy()
    d0["x"] = (d0["condition"] == a).astype(float)

    def fit(d):
        g = d["orig_instance_id"] + "|" + d["cell"]
        keep = d.groupby(g)["y"].transform("nunique") > 1
        d, g = d[keep], g[keep]
        res = ConditionalLogit(d["y"].to_numpy(), d[["x"]].to_numpy(), groups=pd.factorize(g)[0]).fit(disp=False)
        return float(np.asarray(res.params)[0]), int(pd.Series(g).nunique())

    b0, n = fit(d0)
    rng = np.random.default_rng(seed)
    pairs = d0["pair_id"].unique()
    by = {k: v for k, v in d0.groupby("pair_id")}
    boot = []
    for _ in range(n_boot):
        pick = rng.choice(pairs, size=len(pairs), replace=True)
        d = pd.concat([by[k].assign(orig_instance_id=by[k]["orig_instance_id"] + f"#{i}") for i, k in enumerate(pick)])
        try:
            boot.append(fit(d)[0])
        except Exception:
            continue
    boot = np.array(boot)
    lo, hi = np.percentile(boot, [2.5, 97.5]) if len(boot) else (np.nan, np.nan)
    p = max(2 * min((boot >= 0).mean(), (boot <= 0).mean()), 1 / len(boot)) if len(boot) else np.nan
    return {"contrast": f"{a} vs {b}", "OR": math.exp(b0), "ci_lo": math.exp(lo), "ci_hi": math.exp(hi),
            "p_boot": p, "informative": n}


def gaps(d):
    a = d.groupby(["pair_type", "condition", "twin"])["y"].mean().unstack("twin") * 100
    a["gap"] = a["low"] - a["high"]
    return a


def _pair_boot(per_pair, n_boot, rng):
    bs = per_pair[rng.integers(0, len(per_pair), (n_boot, len(per_pair)))].mean(1)
    return per_pair.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5)


def gap_cis(df, n_boot=2000, seed=0):
    """Twin gap (low - high, points) per family x condition with 95% CI over pairs, and for B-swap the change
    of the gap from full to pushdown (prediction A4). Model groups: all, non-reasoning, reasoning."""
    rng = np.random.default_rng(seed)
    reas = df["model"].isin(["Qwen/Qwen3-32B-AWQ", "microsoft/Phi-4-reasoning"])
    rows = []
    for name, g in [("all models", df), ("non-reasoning", df[~reas]), ("reasoning", df[reas])]:
        m = g.groupby(["pair_type", "condition", "pair_id", "cell", "twin"])["y"].mean().unstack("twin").dropna()
        m = ((m["low"] - m["high"]) * 100).groupby(["pair_type", "condition", "pair_id"]).mean()
        for (fam, cond), s in m.groupby(["pair_type", "condition"]):
            gap, lo, hi = _pair_boot(s.to_numpy(), n_boot, rng)
            rows.append({"models": name, "family": fam, "quantity": f"gap {cond}", "points": gap, "ci_lo": lo, "ci_hi": hi})
        b = m.loc["B-swap"].unstack("condition")[["pushdown", "full"]].dropna()
        gap, lo, hi = _pair_boot((b["pushdown"] - b["full"]).to_numpy(), n_boot, rng)
        rows.append({"models": name, "family": "B-swap", "quantity": "gap pushdown - gap full", "points": gap,
                     "ci_lo": lo, "ci_hi": hi})
    return pd.DataFrame(rows)


def analyze(args):
    df = load(args.instances, args.responses)
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    gt = gap_cis(df)
    gt.to_csv(out / "materialize_gaps.csv", index=False)
    if args.gaps_only:
        print(gt.to_markdown(index=False, floatfmt=".1f"))
        return
    reas = df["model"].isin(["Qwen/Qwen3-32B-AWQ", "microsoft/Phi-4-reasoning"])
    groups = [("all models", df), ("non-reasoning", df[~reas]), ("reasoning", df[reas])]
    rows = []
    for name, d in groups:
        for a, b in (("pushdown", "full"), ("pushdown", "random"), ("random", "full")):
            try:
                rows.append({"models": name, **contrast(d, a, b, n_boot=args.boot)})
            except Exception as e:
                rows.append({"models": name, "contrast": f"{a} vs {b}", "error": str(e)[:80]})
    t = pd.DataFrame(rows)
    t.to_csv(out / "materialize_contrasts.csv", index=False)
    acc = (df.groupby(["cell", "condition"])["y"].mean().unstack() * 100).round(1)
    lines = ["# Materialization", "",
             f"{df['orig_instance_id'].nunique()} instances; conditions full (existing step-by-step runs), pushdown, "
             f"random; {len(df)} responses.", "",
             "## Within-instance contrasts (OR of a correct answer; CI and p from resampling whole pairs)", "",
             t.to_markdown(index=False, floatfmt=".3g"), "", "## Accuracy (%) by model and condition", "",
             acc.to_markdown(), "",
             "## Twin gaps with 95% CI over pairs (points; under pushdown/random the twins' orders tables differ "
             "in length, so these are not equal-token contrasts)", "", gt.to_markdown(index=False, floatfmt=".1f"), ""]
    for name, d in groups:
        lines += [f"## Twin gaps (points), {name}", "", gaps(d).round(1).to_markdown(), ""]
    if "completion_tokens" in df:
        tok = df.groupby(["cell", "condition"])["completion_tokens"].median().unstack()
        lines += ["## Median output tokens", "", tok.round(0).to_markdown(), ""]
    (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--instances", default="data/balance/balance_all.jsonl")
    b.add_argument("--out", default="data/materialize/materialize.jsonl")
    a = sub.add_parser("analyze")
    a.add_argument("--instances", default="data/materialize/materialize.jsonl")
    a.add_argument("--responses", default="results/materialize/*.jsonl")
    a.add_argument("--outdir", default="results/materialize")
    a.add_argument("--boot", type=int, default=1000)
    a.add_argument("--gaps-only", action="store_true", help="only the twin-gap table (fast)")
    args = ap.parse_args()
    build(args) if args.cmd == "build" else analyze(args)


if __name__ == "__main__":
    main()

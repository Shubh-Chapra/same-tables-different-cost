"""Plan steering: tell the model which table to start from, on the near-miss pairs (H2/H5 intervention).

Every A-balanced and B-swap instance (data/balance/balance_all.jsonl) is copied twice with one added
sentence before the answer instruction, naming the side to start from:

    customers: "Plan: start from the customers table. First list the customers whose city is X, then go
                through only their orders, and for each of those orders check whether the product's
                category is Y."
    products:  the same with the two sides exchanged.

The tables, the question and the gold answer are unchanged, and the two sentences have the same shape, so
within an instance the only manipulated quantity is the plan the model is asked to follow and with it the
peak intermediate size of that plan, M_steered (DuckDB, stored with every instance). Because the same
instance is seen under both instructions, a within-instance effect of M_steered on accuracy is a causal
effect of the instructed plan's size (given compliance), not of anything about the data.

Predictions are in PREDICTIONS_steer.md. Commands:

    python -m ijoin.steer build                       # -> data/steer/steer.jsonl (1,200 instances)
    python -m ijoin.steer analyze --responses "results/steer/*.jsonl"
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

from .prompts import build_prompt, count_tokens
from .run import load_jsonl

HINT = {
    "customers": ("Plan: start from the customers table. First list the customers whose city is {x}, then go "
                  "through only their orders, and for each of those orders check whether the product's "
                  "category is {y}."),
    "products": ("Plan: start from the products table. First list the products whose category is {y}, then go "
                 "through only their orders, and for each of those orders check whether the customer's "
                 "city is {x}."),
}


def plan_m(inst: dict, first: str) -> int:
    """Peak intermediate size of the plan that starts from `first` and joins orders next."""
    for p in inst["plans"]:
        if p["order"][0] == first and p["order"][1] == "orders":
            return int(p["M"])
    raise ValueError(f"no plan starting from {first} in {inst['instance_id']}")


def make_steered(inst: dict) -> list[dict]:
    x, y = inst["filters"]["customers"][1], inst["filters"]["products"][1]
    out = []
    for side, other in (("customers", "products"), ("products", "customers")):
        s = dict(inst)
        s["instance_id"] = f"{inst['instance_id']}-s{side[0]}"
        s["orig_instance_id"] = inst["instance_id"]
        s["steer"] = side
        s["hint"] = HINT[side].format(x=x, y=y)
        s["M_steered"] = plan_m(inst, side)
        s["M_other_plan"] = plan_m(inst, other)
        s["steer_is_best"] = s["M_steered"] == inst["M_min"]
        s["n_tokens"] = count_tokens(build_prompt(s, "cot"))
        out.append(s)
    return out


def build(args):
    src = load_jsonl(args.instances)
    out = [s for inst in src for s in make_steered(inst)]
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        for s in out:
            f.write(json.dumps(s) + "\n")
    d = pd.DataFrame(out)
    tok = d.groupby("orig_instance_id")["n_tokens"].agg(lambda v: v.max() - v.min())
    print(f"wrote {len(out)} instances from {len(src)} -> {args.out}; "
          f"token difference between the two hints of an instance: max {tok.max()}, median {tok.median()}")
    print(d.groupby(["pair_type", "twin", "steer"])["M_steered"].median().unstack())


# ---------------------------------------------------------------- analysis

_C, _P = re.compile(r"\bC\d{2}\b"), re.compile(r"\bP\d{2}\b")


def first_side(text: str) -> str | None:
    """Which kind of identifier the working mentions first (a coarse compliance check)."""
    if not text:
        return None
    c, p = _C.search(text), _P.search(text)
    if not c and not p:
        return None
    if c and (not p or c.start() < p.start()):
        return "customers"
    return "products"


def load(instances, responses):
    inst = pd.DataFrame(load_jsonl(instances))
    paths = sorted(glob.glob(responses)) or [responses]
    resp = pd.DataFrame([r for p in paths for r in load_jsonl(p)])
    resp["ok"] = resp["error"].isna() if "error" in resp else True
    resp = resp.sort_values(["ok", "timestamp"]).groupby(["model", "mode", "instance_id"]).tail(1)
    resp = resp[resp["ok"]]
    keep = ["instance_id", "orig_instance_id", "pair_id", "pair_type", "twin", "steer", "M_steered",
            "M_other_plan", "M_min", "M_surface", "steer_is_best", "small_side"]
    df = resp.drop(columns=[c for c in keep if c in resp and c != "instance_id"]).merge(inst[keep], on="instance_id")
    # relative to the pair: does the instruction name the low twin's small side? (then the low twin's
    # instructed plan is the small one; otherwise the low twin gets the LARGER instructed plan)
    df["steer_rel"] = np.where(df["steer"] == df["small_side"], "to low twin's small side", "to its large side")
    df["y"] = df["correct"].astype(int)
    df["l_steer"] = np.log2(df["M_steered"].astype(float))
    text = (df.get("reasoning", pd.Series([""] * len(df))).fillna("").astype(str) + "\n"
            + df["content"].fillna("").astype(str))
    df["followed"] = [first_side(t) == s for t, s in zip(text, df["steer"])]
    df["cell"] = df["model"].str.split("/").str[-1] + " | " + df["mode"]
    return df


def clogit(df, n_boot=1000, seed=0):
    """Within (original instance x cell): accuracy on log2 M_steered. CI by resampling whole pairs."""
    from statsmodels.discrete.conditional_models import ConditionalLogit

    def fit(d):
        g = d["orig_instance_id"] + "|" + d["cell"]
        keep = d.groupby(g)["y"].transform("nunique") > 1
        d, g = d[keep], g[keep]
        res = ConditionalLogit(d["y"].to_numpy(), d[["l_steer"]].to_numpy(), groups=pd.factorize(g)[0]).fit(disp=False)
        return float(np.asarray(res.params)[0]), float(np.asarray(res.bse)[0]), int(pd.Series(g).nunique())

    b, se, n = fit(df)
    rng = np.random.default_rng(seed)
    pairs = df["pair_id"].unique()
    by = {k: v for k, v in df.groupby("pair_id")}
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
    p = max(2 * min((boot >= 0).mean(), (boot <= 0).mean()), 1 / max(len(boot), 1)) if len(boot) else np.nan
    return {"OR_per_doubling": math.exp(b), "ci_lo": math.exp(lo), "ci_hi": math.exp(hi), "p_boot": p,
            "p_wald": float(2 * (1 - __import__("scipy").stats.norm.cdf(abs(b / se)))), "informative": n}


def analyze(args):
    df = load(args.instances, args.responses)
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    lines = ["# Plan steering", "",
             f"{df['orig_instance_id'].nunique()} instances x 2 instructions, {len(df)} responses, "
             f"cells: {', '.join(sorted(df['cell'].unique()))}.", ""]

    rows = []
    for scope, d in [("all cells", df)] + list(df.groupby("cell")):
        if d["y"].mean() in (0, 1):
            continue
        for sub, dd in (("all responses", d), ("followed the plan (both versions)", d[d.groupby(
                ["orig_instance_id", "cell"])["followed"].transform("all")])):
            if len(dd) == 0 or dd["y"].nunique() < 2:
                continue
            try:
                rows.append({"scope": scope, "subset": sub, **clogit(dd, n_boot=args.boot if scope == "all cells" else 0)})
            except Exception as e:
                rows.append({"scope": scope, "subset": sub, "error": str(e)[:80]})
    t = pd.DataFrame(rows)
    t.to_csv(out / "steer_clogit.csv", index=False)
    lines += ["## Within-instance effect of the instructed plan's size (primary)", "",
              "Conditional logit of correctness on log2 M_steered, grouped by instance x cell; CI/p_boot from "
              "resampling whole pairs (all cells only). 'followed' is post-treatment: secondary.", "",
              t.to_markdown(index=False, floatfmt=".3g"), ""]

    lines += ["## Accuracy (%) by family, instruction and twin", "",
              "'to low twin's small side': the low twin's instructed plan is the small one (gap predicted > 0). "
              "'to its large side': the low twin gets the larger instructed plan (gap predicted < 0).", ""]
    for name, d in [("all cells", df)] + list(df.groupby("cell")):
        acc = d.groupby(["pair_type", "steer_rel", "twin"])["y"].mean().unstack("twin") * 100
        acc["gap_low_minus_high"] = acc["low"] - acc["high"]
        med = d.groupby(["pair_type", "steer_rel", "twin"])["M_steered"].median().unstack("twin")
        acc["M_steered low / high"] = med["low"].astype(int).astype(str) + " / " + med["high"].astype(int).astype(str)
        lines += [f"**{name}**", "", acc.round(1).to_markdown(), ""]
    comp = df.groupby(["cell", "steer"])["followed"].mean().unstack() * 100
    lines += ["## Compliance (% of responses whose working mentions the instructed side's IDs first)", "",
              comp.round(1).to_markdown(), ""]
    if "completion_tokens" in df:
        tok = df.assign(lt=np.log2(df["completion_tokens"].clip(lower=1))).groupby(
            ["cell", "steer_is_best"])["completion_tokens"].median().unstack()
        lines += ["## Median output tokens: instructed plan is the best plan (True) or not (False)", "",
                  tok.round(0).to_markdown(), ""]
    (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--instances", default="data/balance/balance_all.jsonl")
    b.add_argument("--out", default="data/steer/steer.jsonl")
    a = sub.add_parser("analyze")
    a.add_argument("--instances", default="data/steer/steer.jsonl")
    a.add_argument("--responses", default="results/steer/*.jsonl")
    a.add_argument("--outdir", default="results/steer")
    a.add_argument("--boot", type=int, default=1000)
    args = ap.parse_args()
    build(args) if args.cmd == "build" else analyze(args)


if __name__ == "__main__":
    main()

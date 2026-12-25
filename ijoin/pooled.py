"""Pooled within-pair effects for a chosen set of models, and the dose-response by ratio band.

The per-set summaries (ijoin.analyze) pool every response file in a folder. The near-miss folder
holds both Qwen3-32B (full precision) and Qwen3-32B-AWQ, so pooling it as-is counts Qwen3 twice.
This script pools an explicit model list, one fit per (set, family), and for the dose set breaks
the effect down by the M_min ratio band of each pair.

    python -m ijoin.pooled                       # all sets, writes results/pooled/summary.md
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .analyze import conditional_logit, load

OPEN = ["Qwen/Qwen2.5-14B-Instruct", "microsoft/phi-4", "Qwen/Qwen2.5-72B-Instruct-AWQ",
        "microsoft/Phi-4-reasoning"]
# Mistral-Small-24B-Instruct-2501 was planned but never ran (its 47 GB download exceeded the shared
# scratch quota twice, Nov 2026), so the new families are Llama and Gemma.
NEW = ["casperhansen/llama-3.3-70b-instruct-awq", "RedHatAI/gemma-3-27b-it-quantized.w4a16"]
SETS = {  # name: (instances, responses, {label: models})
    "near-miss (shop)": ("data/balance/balance_all.jsonl", "results/balance/*.jsonl", {
        "pilot models (72B, Qwen3-32B, Phi-4-r)": ["Qwen/Qwen2.5-72B-Instruct-AWQ", "Qwen/Qwen3-32B",
                                                    "microsoft/Phi-4-reasoning"],
        "all open models, Qwen3 full": OPEN + ["Qwen/Qwen3-32B"],
        "all open models, Qwen3 AWQ": OPEN + ["Qwen/Qwen3-32B-AWQ"]}),
    "school schema": ("data/school/school_all.jsonl", "results/school/*.jsonl", {
        "72B, Qwen3-AWQ, Phi-4-r": ["Qwen/Qwen2.5-72B-Instruct-AWQ", "Qwen/Qwen3-32B-AWQ",
                                    "microsoft/Phi-4-reasoning"]}),
    "table order reversed": ("data/balance/b_swap_rev.jsonl", "results/balance_rev/*.jsonl", {
        "72B, Qwen3-AWQ, Phi-4-r": ["Qwen/Qwen2.5-72B-Instruct-AWQ", "Qwen/Qwen3-32B-AWQ",
                                    "microsoft/Phi-4-reasoning"],
        "all open models, Qwen3 AWQ": OPEN + ["Qwen/Qwen3-32B-AWQ"]}),
    "dose (all bands)": ("data/dose/dose_all.jsonl", "results/dose/*.jsonl", {
        "72B, Qwen3-AWQ, Phi-4-r": ["Qwen/Qwen2.5-72B-Instruct-AWQ", "Qwen/Qwen3-32B-AWQ",
                                    "microsoft/Phi-4-reasoning"]}),
    # round 3 (Nov 2026); a set is skipped until its results exist
    "near-miss, new families": ("data/balance/balance_all.jsonl", "results/balance_new/*.jsonl;results/balance/*.jsonl", {
        "Llama, Gemma": NEW,
        "all seven open models, Qwen3 AWQ": OPEN + ["Qwen/Qwen3-32B-AWQ"] + NEW}),
    "SUM queries": ("data/ext/ext_all.jsonl", "results/ext/*.jsonl", {
        "72B, Qwen3-AWQ, Phi-4-r": ["Qwen/Qwen2.5-72B-Instruct-AWQ", "Qwen/Qwen3-32B-AWQ",
                                    "microsoft/Phi-4-reasoning"]}, "SUM-"),
    "4-table star": ("data/ext/ext_all.jsonl", "results/ext/*.jsonl", {
        "72B, Qwen3-AWQ, Phi-4-r": ["Qwen/Qwen2.5-72B-Instruct-AWQ", "Qwen/Qwen3-32B-AWQ",
                                    "microsoft/Phi-4-reasoning"]}, "STAR-"),
}


def load_any(inst, resp, prefix=""):
    """`resp` may hold several globs separated by ';'. Returns None if none of them has files."""
    import glob
    frames = [load(inst, r)[1] for r in resp.split(";") if glob.glob(r)]
    if not frames:
        return None
    df = pd.concat(frames, ignore_index=True)
    df = df.sort_values("timestamp").groupby(["model", "mode", "instance_id"]).tail(1)
    return df[df["pair_id"].str.startswith(prefix)] if prefix else df


def clogit_rows(df, set_name, label, n_boot):
    rows = []
    for ptype in sorted(df["pair_type"].dropna().unique()):
        r = conditional_logit(df, ptype, n_boot=n_boot)
        if r is None:
            continue
        rows.append({"set": set_name, "models": label, "pair_type": ptype, "metric": r["metric"],
                     "OR_per_doubling": r["odds_ratio_per_doubling_M"], "ci_lo": r["ci"][0], "ci_hi": r["ci"][1],
                     "p": r["p"], "pair_ci_lo": r.get("pair_ci", (np.nan,))[0],
                     "pair_ci_hi": r.get("pair_ci", (np.nan, np.nan))[1], "pair_p": r.get("pair_p", np.nan),
                     "informative": r["informative_pairs"]})
    return rows


def joint_rows(df, set_name, label):
    """Within-pair effects of log2 M_min and log2 M_surface fitted together (sets where the two vary
    independently across pairs, e.g. SUM and star: M_surface is smaller on the high twin in ~57%)."""
    import math
    from statsmodels.discrete.conditional_models import ConditionalLogit
    d = df[df["ok"]].copy()
    d["group"] = d["cell"] + "/" + d["pair_id"]
    d = d[d.groupby("group")["correct"].transform("nunique") > 1]
    if d["group"].nunique() < 10:
        return []
    X = pd.DataFrame({"log2_M_min": np.log2(d["M_min"]), "log2_M_surface": np.log2(d["M_surface"])})
    res = ConditionalLogit(d["correct"].astype(int), X, groups=d["group"]).fit(disp=False)
    return [{"set": set_name, "models": label, "pair_type": "joint", "metric": m,
             "OR_per_doubling": math.exp(res.params[m]), "ci_lo": math.exp(res.params[m] - 1.96 * res.bse[m]),
             "ci_hi": math.exp(res.params[m] + 1.96 * res.bse[m]), "p": res.pvalues[m],
             "informative": int(d["group"].nunique())} for m in X.columns]


def dose_table(df, n_boot=5000, seed=0):
    """Gap (low minus high twin accuracy) per ratio band, per cell and pooled over cells,
    with a bootstrap CI that resamples pairs (all cells of a pair together)."""
    rng = np.random.default_rng(seed)
    d = df[df["ok"]].copy()
    w = d.pivot_table(index=["cell", "pair_id"], columns="twin", values="correct", aggfunc="first").dropna()
    w = w.astype(int).reset_index()
    m = d.pivot_table(index="pair_id", columns="twin", values="M_min", aggfunc="first")
    w["ratio"] = w["pair_id"].map(m["high"] / m["low"])
    w["band"] = w["pair_id"].str.split("-").str[0]
    w["diff"] = w["low"] - w["high"]
    rows = []
    for band, g in w.groupby("band"):
        for cell, gc in list(g.groupby("cell")) + [("pooled", g)]:
            per_pair = gc.groupby("pair_id")["diff"].mean()
            v = per_pair.to_numpy()
            boots = v[rng.integers(0, len(v), size=(n_boot, len(v)))].mean(axis=1) * 100
            rows.append({"band": band, "cell": cell, "median_ratio": gc["ratio"].median(), "pairs": len(v),
                         "acc_low": gc["low"].mean() * 100, "acc_high": gc["high"].mean() * 100,
                         "gap_pts": v.mean() * 100, "ci_lo": np.percentile(boots, 2.5),
                         "ci_hi": np.percentile(boots, 97.5)})
    t = pd.DataFrame(rows)
    # trend: does the pooled gap grow with log2(ratio)? weighted LS over pair-level diffs
    pairs = w.groupby("pair_id").agg(diff=("diff", "mean"), ratio=("ratio", "first"))
    x, y = np.log2(pairs["ratio"].to_numpy()), pairs["diff"].to_numpy() * 100
    slope = np.polyfit(x, y, 1)[0]
    bs = []
    for _ in range(n_boot):
        i = rng.integers(0, len(x), len(x))
        bs.append(np.polyfit(x[i], y[i], 1)[0])
    trend = {"slope_pts_per_doubling": slope, "ci": tuple(np.percentile(bs, [2.5, 97.5])),
             "p": min(1.0, 2 * min((np.array(bs) <= 0).mean(), (np.array(bs) >= 0).mean()))}
    return t, trend


BUDGET_MODELS = ["Qwen/Qwen3-32B-AWQ", "microsoft/Phi-4-reasoning"]
BUDGET_MODES = ["b500", "b1000", "b2000", "b3000", "b4000", "cot"]
BUDGET_SETS = {  # name: (instances, capped responses, uncapped reference responses)
    "shop": ("data/balance/balance_all.jsonl", "results/budget/*.jsonl", "results/balance/*.jsonl"),
    "school": ("data/school/school_all.jsonl", "results/budget_school/*.jsonl", "results/school/*.jsonl"),
}


def budget_rows(n_boot, name="shop"):
    """Budget forcing (capped modes) next to the uncapped 'cot' runs of the same models on the same
    pairs. One fit per (budget, family), pooled over both models."""
    inst, capped, uncapped = BUDGET_SETS[name]
    b = load_any(inst, capped)
    if b is None:
        return pd.DataFrame()
    _, ref = load(inst, uncapped)
    d = pd.concat([b, ref[ref["mode"] == "cot"]])
    d = d[d["model"].isin(BUDGET_MODELS)]
    rows = []
    for mode in BUDGET_MODES:
        s = d[d["mode"] == mode]
        if s.empty:
            continue
        for r in clogit_rows(s, f"budget forcing ({name})", "Qwen3-AWQ, Phi-4-r", n_boot):
            g = s[s["ok"] & (s["pair_type"] == r["pair_type"])]
            w = g.pivot_table(index=["model", "pair_id"], columns="twin", values="correct",
                              aggfunc="first").dropna().astype(int)
            rows.append(dict(r, budget=mode if mode != "cot" else "uncapped",
                             acc_low=w["low"].mean() * 100, acc_high=w["high"].mean() * 100,
                             gap_pts=(w["low"] - w["high"]).mean() * 100,
                             forced_pct=g["forced"].notna().mean() * 100 if "forced" in g else 0.0))
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--outdir", default="results/pooled")
    ap.add_argument("--pair-boot", type=int, default=1000)
    args = ap.parse_args()
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)

    rows, dose = [], None
    for set_name, (inst, resp, groups, *prefix) in SETS.items():
        df = load_any(inst, resp, prefix[0] if prefix else "")
        if df is None:
            print(f"{set_name}: no results yet, skipped")
            continue
        for label, models in groups.items():
            sub = df[df["model"].isin(models)]
            missing = sorted(set(models) - set(sub["model"]))
            if missing:
                print(f"{set_name}: no responses for {missing}")
            for scope, s in [("all modes", sub), ("reasoning/step only", sub[sub["mode"] == "cot"])]:
                rows += [dict(r, modes=scope) for r in clogit_rows(s, set_name, label, args.pair_boot)]
                if set_name in ("SUM queries", "4-table star"):
                    rows += [dict(r, modes=scope) for r in joint_rows(s, set_name, label)]
            if set_name.startswith("dose"):
                dose = dose_table(sub)
            print(f"done: {set_name} / {label}")
    t = pd.DataFrame(rows)
    t.to_csv(out / "pooled.csv", index=False)
    lines = ["# Pooled within-pair effects", "",
             "Conditional logit of correctness on log2(metric), grouped by (model, mode, pair); OR < 1 means "
             "larger intermediate state, lower accuracy. pair_ci/pair_p resample whole pairs.", "",
             t.to_markdown(index=False, floatfmt=".3g"), ""]
    if dose is not None:
        dt, trend = dose
        dt.to_csv(out / "dose_bands.csv", index=False)
        lines += ["# Dose-response (A-balanced pairs by M_min ratio band)", "",
                  f"Pooled gap slope: **{trend['slope_pts_per_doubling']:+.2f} pts per doubling of the ratio** "
                  f"(95% CI {trend['ci'][0]:+.2f} to {trend['ci'][1]:+.2f}, bootstrap p = {trend['p']:.3f})", "",
                  dt.to_markdown(index=False, floatfmt=".3g"), ""]
    bt = pd.concat([budget_rows(args.pair_boot, n).assign(budget_set=n) for n in BUDGET_SETS], ignore_index=True)
    if not bt.empty:
        bt.to_csv(out / "budget.csv", index=False)
        cols = ["budget_set", "budget", "pair_type", "acc_low", "acc_high", "gap_pts", "forced_pct", "OR_per_doubling",
                "ci_lo", "ci_hi", "p", "pair_ci_lo", "pair_ci_hi", "informative"]
        lines += ["# Budget forcing (thinking capped at B tokens, then answer read out)", "",
                  "Pooled over Qwen3-32B-AWQ and Phi-4-reasoning; 'uncapped' = the cot runs in results/balance. "
                  "forced_pct = share of responses whose thinking or answer was cut and then forced.", "",
                  bt[cols].to_markdown(index=False, floatfmt=".3g"), ""]
    (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

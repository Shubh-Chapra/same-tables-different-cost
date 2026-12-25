"""Trace analysis (H2/H3): which plan did the model follow, how many intermediate rows did it
write down (its working set, M_model), did it get the first filter right, and does the
low/high-twin gap shrink once the working set is accounted for?

Uses the step-by-step (cot) responses only. Order ids (O###) and customer ids (C##) in the
trace are matched against the true row sets of each instance:
  S_C   orders of the target-city customers          (customer-first intermediate)
  S_2   orders whose product category / status match  (second-filter-first intermediate)
  S_ans S_C and S_2                                   (the rows that count)

    python -m ijoin.traces --instances data/pilot/instances.jsonl --responses "results/local/*.jsonl" --outdir results/traces_local
"""
from __future__ import annotations

import argparse
import glob
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

from .run import load_jsonl

ORDER_RE = re.compile(r"\bO\d{3}\b")
CUST_RE = re.compile(r"\bC\d{2}\b")


def row_sets(inst: dict) -> dict:
    t = inst["tables"]
    city = inst["filters"]["customers"][1]
    target_c = {r[0] for r in t["customers"]["rows"] if r[2] == city}
    orders = t["orders"]["rows"]
    if inst["schema"] == "chain3":
        cat = inst["filters"]["products"][1]
        target_p = {r[0] for r in t["products"]["rows"] if r[2] == cat}
        s2 = {o[0] for o in orders if o[2] in target_p}
    else:
        status = inst["filters"]["orders"][1]
        s2 = {o[0] for o in orders if o[2] == status}
    s_c = {o[0] for o in orders if o[1] in target_c}
    return {"target_c": target_c, "S_C": s_c, "S_2": s2, "S_ans": s_c & s2,
            "all": {o[0] for o in orders}, "customers": {r[0] for r in t["customers"]["rows"]}}


def frac(a: set, b: set) -> float:
    return len(a & b) / len(b) if b else float("nan")


def classify(m: set, s: dict) -> str:
    other = s["all"] - s["S_C"] - s["S_2"]
    if frac(m, other) >= 0.5:
        return "full-scan"
    c_only, s2_only = s["S_C"] - s["S_2"], s["S_2"] - s["S_C"]
    rc, r2 = frac(m, s["S_C"]), frac(m, s["S_2"])
    rc_only = frac(m, c_only) if c_only else 0.0
    r2_only = frac(m, s2_only) if s2_only else 0.0
    if rc >= 0.6 and r2_only < 0.5:
        return "customer-first"
    if r2 >= 0.6 and rc_only < 0.5:
        return "second-filter-first"
    if len(m) <= max(2, 2 * len(s["S_ans"])):
        return "sparse"
    return "mixed"


def trace_row(r: dict, inst: dict) -> dict:
    text = (r.get("reasoning") or "") + "\n" + (r.get("content") or "")
    s = row_sets(inst)
    hits = list(ORDER_RE.finditer(text))
    m = {h.group() for h in hits} & s["all"]
    first_order = hits[0].start() if hits else len(text)
    listed_c = set(CUST_RE.findall(text[:first_order])) & s["customers"]
    return {
        "model": r["model"], "instance_id": r["instance_id"], "pair_id": r["pair_id"], "twin": r["twin"],
        "correct": bool(r.get("correct")), "plan": classify(m, s),
        "rows_written": len(m),
        "recall_S_C": frac(m, s["S_C"]), "recall_S_2": frac(m, s["S_2"]), "recall_ans": frac(m, s["S_ans"]),
        "invented_ids": len({h.group() for h in hits} - s["all"]),
        "filter1_exact": listed_c == s["target_c"],
        "filter1_missing": len(s["target_c"] - listed_c), "filter1_extra": len(listed_c - s["target_c"]),
        "size_S_C": len(s["S_C"]), "size_S_2": len(s["S_2"]),
    }


def gap_with_and_without_workset(df: pd.DataFrame):
    """Conditional logit (one stratum per model x pair): does the twin effect shrink
    when the number of rows the model wrote down is added?"""
    from statsmodels.discrete.conditional_models import ConditionalLogit
    d = df.copy()
    d["high"] = (d["twin"] == "high").astype(int)
    d["log2_rows"] = np.log2(d["rows_written"] + 1)
    d["group"] = d["model"] + "/" + d["pair_id"]
    d = d[d.groupby("group")["correct"].transform("nunique") > 1]
    if d["group"].nunique() < 10:
        return None
    out = {}
    for name, cols in [("twin only", ["high"]), ("twin + rows written", ["high", "log2_rows"])]:
        res = ConditionalLogit(d["correct"].astype(int), d[cols], groups=d["group"]).fit(disp=False)
        out[name] = {c: (math.exp(res.params[c]), res.pvalues[c]) for c in cols}
    out["n_pairs"] = int(d["group"].nunique())
    return out


def fmt(df):
    return df.to_markdown(floatfmt=".2f") if not df.empty else "_none_"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--instances", default="data/pilot/instances.jsonl")
    ap.add_argument("--responses", default="results/local/*.jsonl")
    ap.add_argument("--outdir", default="results/traces_local")
    args = ap.parse_args()

    insts = {i["instance_id"]: i for i in load_jsonl(args.instances)}
    rows = []
    for path in sorted(glob.glob(args.responses)):
        for r in load_jsonl(path):
            if r["mode"] == "cot" and not r.get("error") and r["instance_id"] in insts:
                rows.append(trace_row(r, insts[r["instance_id"]]))
    df = pd.DataFrame(rows)
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / "traces.csv", index=False)

    plans = (df.groupby(["model", "twin"])["plan"].value_counts(normalize=True).mul(100)
             .unstack("plan").fillna(0).round(0))
    acc_by_plan = df.groupby(["plan", "twin"])["correct"].agg(["mean", "size"]).unstack("twin")
    work = df.groupby(["model", "twin"]).agg(
        accuracy=("correct", "mean"), rows_written=("rows_written", "median"),
        size_S_C=("size_S_C", "median"), filter1_exact=("filter1_exact", "mean"),
        recall_S_C=("recall_S_C", "mean"), invented_ids=("invented_ids", "mean")).unstack("twin")
    cf = df[df["plan"] == "customer-first"]
    cf_fid = cf.groupby(["model", "twin"]).agg(
        n=("correct", "size"), accuracy=("correct", "mean"),
        recall_S_C=("recall_S_C", "mean"), recall_ans=("recall_ans", "mean")).unstack("twin")
    mediation = gap_with_and_without_workset(df)

    lines = [
        "# Trace analysis (step-by-step responses)", "",
        f"{len(df)} traces from {df['model'].nunique()} models. Plans are inferred from which order ids the "
        "trace writes down (heuristic; validate on a hand-labelled sample before publishing).", "",
        "## Plan the model followed (% of traces)", "", fmt(plans), "",
        "## Working set, first filter, accuracy (rows_written and size_S_C are medians)", "", fmt(work), "",
        "## Accuracy by plan and twin", "", fmt(acc_by_plan), "",
        "## Customer-first traces: did the model write down the full intermediate?", "",
        "recall_S_C = share of the target customers' orders the trace lists; recall_ans = share of answer rows listed.", "",
        fmt(cf_fid), "",
        "## Does the working set explain the twin gap? (conditional logit, odds ratios)", "",
    ]
    if mediation:
        for k in ("twin only", "twin + rows written"):
            lines.append(f"- **{k}**: " + "; ".join(f"{c}: OR {v[0]:.2f} (p = {v[1]:.2g})" for c, v in mediation[k].items()))
        lines.append(f"- informative model-pair strata: {mediation['n_pairs']}")
        lines.append("")
        lines.append("If the twin odds ratio moves toward 1 once rows written is added, the rows the model "
                     "actually holds account for the gap; if it stays, near-miss rows (selectivity) remain a candidate.")
    else:
        lines.append("_not enough discordant pairs_")
    (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

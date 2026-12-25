"""Does the high-state twin cost more output tokens? (accuracy can be at ceiling while effort is not)

For every model x mode x family, compare output tokens on the two twins of each pair:
geometric-mean ratio high/low with a 95% bootstrap CI over pairs, and the share of pairs where
the high twin is longer. Answer-only cells (either twin's median output < 40 tokens) are skipped: their
length carries no work. For Claude direct mode, whose working is visible, also count how many
product and order identifiers the answer writes.

    python -m ijoin.tokens --instances data/balance/balance_all.jsonl \
        --responses "results/balance/*.jsonl" "results/frontier_balance/*.jsonl" --out results/tokens
"""
from __future__ import annotations

import argparse
import glob
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from .run import load_jsonl

MIN_MEDIAN_TOKENS = 40


def load(instances, patterns):
    inst = {i["instance_id"]: i for i in load_jsonl(instances)}
    rows = {}
    for pat in patterns:
        for f in glob.glob(pat):
            for r in load_jsonl(f):
                if r.get("error") or r["mode"].startswith("_") or r.get("completion_tokens") is None:
                    continue
                if r["instance_id"] in inst:
                    rows[(r["model"], r["mode"], r["instance_id"])] = r
    return inst, rows


def paired(inst, rows):
    out = []
    for (model, mode, iid), lo in rows.items():
        i = inst[iid]
        if i["twin"] != "low":
            continue
        hi = rows.get((model, mode, iid[: -len("low")] + "high"))
        if hi is None:
            continue
        out.append({"model": model, "mode": mode, "family": i["pair_type"], "small_side": i.get("small_side"),
                    "pair_id": i["pair_id"], "tok_low": lo["completion_tokens"], "tok_high": hi["completion_tokens"],
                    "text_low": lo.get("content") or "", "text_high": hi.get("content") or ""})
    return pd.DataFrame(out)


def ratio_table(p, n_boot=4000, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for (model, mode, family), g in p.groupby(["model", "mode", "family"]):
        if min(g["tok_low"].median(), g["tok_high"].median()) < MIN_MEDIAN_TOKENS:
            continue
        d = np.log2((g["tok_high"].to_numpy() + 1) / (g["tok_low"].to_numpy() + 1))
        boot = np.array([rng.choice(d, size=len(d)).mean() for _ in range(n_boot)])
        lo, hi = np.percentile(boot, [2.5, 97.5])
        rows.append({"model": model, "mode": mode, "family": family, "pairs": len(g),
                     "median_low": g["tok_low"].median(), "median_high": g["tok_high"].median(),
                     "ratio": 2 ** d.mean(), "ci_lo": 2 ** lo, "ci_hi": 2 ** hi,
                     "share_high_longer": (g["tok_high"] > g["tok_low"]).mean()})
    return pd.DataFrame(rows)


def mention_table(p):
    """Identifiers written in visible (direct-mode) Claude answers, by family, selective side and twin."""
    d = p[p["model"].str.startswith("claude") & (p["mode"] == "direct")]
    keep = d.groupby("model")[["tok_low", "tok_high"]].transform("median").min(axis=1) >= MIN_MEDIAN_TOKENS
    d = d[keep]  # answer-only models write nothing
    rows = []
    for (model, family, side), g in d.groupby(["model", "family", "small_side"]):
        row = {"model": model, "family": family, "small_side": side, "pairs": len(g)}
        for twin in ("low", "high"):
            txt = g[f"text_{twin}"]
            row[f"prod_ids_{twin}"] = txt.map(lambda t: len(re.findall(r"\bP\d{2,}\b", t))).median()
            row[f"order_ids_{twin}"] = txt.map(lambda t: len(re.findall(r"\bO\d{3,}\b", t))).median()
        rows.append(row)
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--instances", default="data/balance/balance_all.jsonl")
    ap.add_argument("--responses", nargs="+", default=["results/balance/*.jsonl", "results/frontier_balance/*.jsonl"])
    ap.add_argument("--out", default="results/tokens")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    inst, rows = load(args.instances, args.responses)
    p = paired(inst, rows)
    t = ratio_table(p)
    m = mention_table(p)
    t.to_csv(out / "token_ratios.csv", index=False)
    m.to_csv(out / "visible_mentions.csv", index=False)
    (out / "summary.md").write_text("\n".join([
        "# Output tokens on high- vs low-state twins", "",
        "ratio = geometric mean of (high+1)/(low+1) output tokens; 95% bootstrap CI over pairs. "
        f"Cells where either twin's median output is < {MIN_MEDIAN_TOKENS} tokens are answer-only and skipped.", "",
        t.to_markdown(index=False, floatfmt=".3g"), "",
        "## Identifiers written in visible Claude direct-mode answers (medians)", "",
        m.to_markdown(index=False, floatfmt=".3g") if not m.empty else "_none_", ""]), encoding="utf-8")
    print(t.to_string(index=False))
    print(m.to_string(index=False))
    print(f"\nreport: {out / 'summary.md'}")


if __name__ == "__main__":
    main()

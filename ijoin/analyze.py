"""Paired accuracy gaps, McNemar tests, effort, error types and the go/no-go rule.

    python -m ijoin.analyze                      # reads data/pilot + results/pilot
    python -m ijoin.analyze --responses "results/local/*.jsonl" --outdir results/local

Decision rule (pre-registered in the research brief, Phase 0 step 5): GO if at least two
models show a paired gap (low-twin accuracy minus high-twin accuracy) of >= 10 points
with exact McNemar p < 0.01 on Type A pairs, in at least one prompting mode. The rule applies
to the main pilot only; other pair families (controls, balance families) are reported without a verdict.

Pair types:  A (M_min differs), A-pushdown-control (M_late differs), A-balanced (M_min differs,
near-miss total fixed), B-swap (M_min and near-miss total fixed, prompt-order plan differs).
"""
from __future__ import annotations

import argparse
import glob
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest

from .run import load_jsonl

GAP_PTS, ALPHA, MIN_MODELS = 10.0, 0.01, 2
LOW_COLOR, HIGH_COLOR = "#2a78d6", "#eb6834"
# the quantity that differs between the twins of each family
METRIC = {"A": "M_min", "A-balanced": "M_min", "B-swap": "M_surface", "B-swap-rev": "M_surface",
          "A-pushdown-control": "M_late_min"}


def load(instances_path, responses_path):
    """`responses_path` may be a file or a glob such as 'results/local/*.jsonl'."""
    inst = pd.DataFrame(load_jsonl(instances_path))
    paths = sorted(glob.glob(responses_path)) or [responses_path]
    resp = pd.DataFrame([r for p in paths for r in load_jsonl(p)])
    if resp.empty:
        raise SystemExit(f"no responses in {responses_path}")
    # one record per job: latest successful one, else the latest error
    resp["ok"] = resp.get("error").isna() if "error" in resp else True
    resp = resp.sort_values(["ok", "timestamp"]).groupby(["model", "mode", "instance_id"]).tail(1)
    keep = ["instance_id", "pair_type", "schema", "template", "answer", "M_min", "M_surface",
            "M_late_min", "n_tokens", "shortcuts"]
    keep += [c for c in ("small_side", "near_miss_total") if c in inst.columns]
    df = resp.merge(inst[keep], on="instance_id", how="left")
    df["cell"] = df["model"] + " | " + df["mode"]
    return inst, df


def holm(pvals):
    order = np.argsort(pvals)
    adj, running = np.empty(len(pvals)), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvals) - rank) * pvals[i]))
        adj[i] = running
    return adj


def _paired_row(g, cell, ptype, split, rng, n_boot):
    w = g.pivot_table(index="pair_id", columns="twin", values="correct", aggfunc="first").dropna()
    if w.empty:
        return None
    lo, hi = w["low"].astype(int).to_numpy(), w["high"].astype(int).to_numpy()
    n = len(lo)
    b, c = int(((lo == 1) & (hi == 0)).sum()), int(((lo == 0) & (hi == 1)).sum())
    p = binomtest(b, b + c, 0.5).pvalue if b + c else 1.0
    diffs = lo - hi
    boots = diffs[rng.integers(0, n, size=(n_boot, n))].mean(axis=1) * 100
    model, mode = cell.split(" | ")
    gsub = g[g["pair_id"].isin(w.index)]
    eff = gsub.groupby("twin")["completion_tokens"].mean()
    return {
        "model": model, "mode": mode, "pair_type": ptype, "split": split, "pairs": n,
        "acc_low": lo.mean() * 100, "acc_high": hi.mean() * 100, "gap_pts": diffs.mean() * 100,
        "ci_lo": np.percentile(boots, 2.5), "ci_hi": np.percentile(boots, 97.5),
        "low_only": b, "high_only": c, "mcnemar_p": p,
        "unparsed_pct": gsub["pred"].isna().mean() * 100,
        "truncated_pct": (gsub["finish_reason"] == "length").mean() * 100,
        "out_tok_low": eff.get("low", np.nan), "out_tok_high": eff.get("high", np.nan),
    }


def paired_table(df, n_boot=10000, seed=0):
    """One row per (model, mode, pair type); A-balanced is also split by which side was selective."""
    rng = np.random.default_rng(seed)
    rows = []
    for (cell, ptype), g in df[df["ok"]].groupby(["cell", "pair_type"]):
        rows.append(_paired_row(g, cell, ptype, "all", rng, n_boot))
        if ptype == "A-balanced" and "small_side" in g:
            for side, gs in g.groupby("small_side"):
                rows.append(_paired_row(gs, cell, ptype, f"small={side}", rng, n_boot))
    t = pd.DataFrame([r for r in rows if r])
    if not t.empty:
        t["holm_p"] = np.nan
        for ptype, idx in t.groupby("pair_type").groups.items():
            t.loc[idx, "holm_p"] = holm(t.loc[idx, "mcnemar_p"].to_numpy())
        t["passes"] = (t["gap_pts"] >= GAP_PTS) & (t["mcnemar_p"] < ALPHA)
    return t


def conditional_logit(df, ptype="A", n_boot=0):
    """Within-pair effect of log2(the family's metric) on correctness, pooled over cells."""
    from statsmodels.discrete.conditional_models import ConditionalLogit
    metric = METRIC[ptype]
    d = df[df["ok"] & (df["pair_type"] == ptype)].copy()
    if d.empty:
        return None
    d["group"] = d["cell"] + "/" + d["pair_id"]
    d["log2M"] = np.log2(d[metric])
    d = d[d.groupby("group")["correct"].transform("nunique") > 1]
    if d["group"].nunique() < 10:
        return None
    res = ConditionalLogit(d["correct"].astype(int), d[["log2M"]], groups=d["group"]).fit(disp=False)
    beta, se = res.params["log2M"], res.bse["log2M"]
    out = {"metric": metric, "odds_ratio_per_doubling_M": math.exp(beta),
           "ci": (math.exp(beta - 1.96 * se), math.exp(beta + 1.96 * se)),
           "p": res.pvalues["log2M"], "informative_pairs": int(d["group"].nunique())}
    out.update(pair_bootstrap(d, n_boot))
    return out


def pair_bootstrap(d, n_boot, seed=0):
    """The pooled fit treats each model-mode cell of a pair as independent, but every model
    sees the same pairs. Resample whole pairs (all their cells together) and refit, giving a
    percentile CI and a two-sided bootstrap p that respect that dependence."""
    from statsmodels.discrete.conditional_models import ConditionalLogit
    if not n_boot:
        return {}
    rng = np.random.default_rng(seed)
    by_pair = {p: g for p, g in d.groupby("pair_id")}
    ids = list(by_pair)
    betas = []
    for _ in range(n_boot):
        parts = [by_pair[p].assign(group=by_pair[p]["group"] + f"#{k}")
                 for k, p in enumerate(rng.choice(ids, size=len(ids), replace=True))]
        b = pd.concat(parts)
        try:
            betas.append(ConditionalLogit(b["correct"].astype(int), b[["log2M"]],
                                          groups=b["group"]).fit(disp=False).params["log2M"])
        except Exception:  # a degenerate resample (no variation) carries no information
            continue
    betas = np.array(betas)
    lo, hi = np.percentile(betas, [2.5, 97.5])
    p = min(1.0, 2 * min((betas >= 0).mean(), (betas <= 0).mean()))
    return {"pair_ci": (math.exp(lo), math.exp(hi)), "pair_p": max(p, 1 / len(betas)), "pair_boots": len(betas)}


def error_types(df):
    """Share of wrong answers that equal a shortcut (e.g. a dropped filter)."""
    rows = []
    wrong = df[df["ok"] & ~df["correct"] & df["pred"].notna()]
    for (cell, twin), g in wrong.groupby(["cell", "twin"]):
        row = {"cell": cell, "twin": twin, "wrong": len(g),
               "over_pct": (g["pred"] > g["answer"]).mean() * 100}
        names = sorted({k for s in g["shortcuts"] for k in s})
        for k in names:
            row[f"={k}_pct"] = np.mean([s.get(k) == p for s, p in zip(g["shortcuts"], g["pred"])]) * 100
        rows.append(row)
    return pd.DataFrame(rows)


def guess_baseline(df):
    """Accuracy per cell next to the best constant guess and the model's own most common answer.
    A model reading the data should beat the constant guess; one answering from priors would
    sit at or below it."""
    rows = []
    for cell, g in df[df["ok"]].groupby("cell"):
        gold = g.drop_duplicates("pair_id").assign(a=lambda x: x["answer"])["answer"]
        modal = g["pred"].dropna().value_counts()
        rows.append({"cell": cell, "n": len(g), "accuracy_pct": g["correct"].mean() * 100,
                     "constant_guess_pct": gold.value_counts(normalize=True).max() * 100,
                     "most_common_answer": modal.index[0] if len(modal) else None,
                     "its_share_pct": modal.iloc[0] / modal.sum() * 100 if len(modal) else np.nan})
    return pd.DataFrame(rows)


def plot(t, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    t = t.sort_values(["pair_type", "split", "model", "mode"]).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8, 0.45 * len(t) + 1.4))
    y = np.arange(len(t))[::-1]
    for yi, (_, r) in zip(y, t.iterrows()):
        ax.plot([r["acc_high"], r["acc_low"]], [yi, yi], color="#c3c2b7", lw=2, zorder=1)
    ax.scatter(t["acc_low"], y, s=60, color=LOW_COLOR, label="low-M twin", zorder=2, edgecolor="#fcfcfb", lw=2)
    ax.scatter(t["acc_high"], y, s=60, color=HIGH_COLOR, label="high-M twin", zorder=2, edgecolor="#fcfcfb", lw=2)
    for yi, (_, r) in zip(y, t.iterrows()):
        star = " *" if r["passes"] else ""
        ax.text(102, yi, f"{r['gap_pts']:+.0f} pts{star}", va="center", fontsize=8, color="#52514e")
    labels = [f"{r.model.split('/')[-1]} · {r['mode']} · {r.pair_type}" + (f" · {r.split}" if r.split != "all" else "")
              for _, r in t.iterrows()]
    ax.set_yticks(y, labels, fontsize=8)
    ax.set_xlim(0, 115)
    ax.set_xlabel("accuracy (%)", color="#52514e")
    ax.set_title("Same tables, same answer: accuracy on low-M vs high-M twins", fontsize=10, loc="left")
    ax.grid(axis="x", color="#f0efec")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.legend(loc="upper right", bbox_to_anchor=(1, -0.1), ncol=2, fontsize=8, frameon=False)
    fig.text(0.01, 0.005, "* gap >= 10 pts and McNemar p < 0.01", fontsize=7, color="#898781")
    fig.tight_layout()
    fig.savefig(path, dpi=160, facecolor="#fcfcfb")
    plt.close(fig)


def fmt(df):
    return df.to_markdown(index=False, floatfmt=".3g") if not df.empty else "_none_"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--instances", default="data/pilot/instances.jsonl")
    ap.add_argument("--responses", default="results/pilot/responses.jsonl")
    ap.add_argument("--outdir", default="results/pilot")
    ap.add_argument("--pair-boot", type=int, default=1000,
                    help="resamples for the pair-clustered CI of the pooled effect (0 = skip)")
    args = ap.parse_args()
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)

    _, df = load(args.instances, args.responses)
    n_err = int((~df["ok"]).sum())
    t = paired_table(df)
    t.to_csv(out / "paired_results.csv", index=False)
    clogits = {pt: conditional_logit(df, pt, n_boot=args.pair_boot) for pt in sorted(df["pair_type"].dropna().unique()) if pt in METRIC}
    errs = error_types(df)
    errs.to_csv(out / "error_types.csv", index=False)
    guess = guess_baseline(df)
    by_template = (df[df["ok"]].groupby(["cell", "pair_type", "template", "twin"])["correct"].mean().mul(100)
                   .unstack("twin").reset_index())

    a = t[(t["pair_type"] == "A") & (t["split"] == "all")]
    no_tables = "variant" in df and (df["variant"] == "no-tables").any()
    if a.empty or no_tables:
        passing, verdict_line = [], ("**Decision: n/a** - the GO rule applies to the main Type A pilot with full prompts; "
                                     "this run is a control or another pair family.")
    else:
        passing = sorted(a.loc[a["passes"], "model"].unique())
        verdict = "GO" if len(passing) >= MIN_MODELS else "NO-GO"
        verdict_line = (f"**Decision: {verdict}** - {len(passing)} model(s) pass the rule "
                        f"(gap >= {GAP_PTS:.0f} pts, McNemar p < {ALPHA}) on Type A pairs: {', '.join(passing) or 'none'}.")
    warnings = []
    for _, r in t[t["split"] == "all"].iterrows():
        tag = f"{r.model} | {r['mode']} | {r.pair_type}"
        if r["acc_low"] > 95 and r["acc_high"] > 95:
            warnings.append(f"{tag}: ceiling (both twins > 95%) - uninformative")
        if r["acc_low"] < 20 and r["acc_high"] < 20:
            warnings.append(f"{tag}: floor (both twins < 20%) - uninformative")
        if r["truncated_pct"] > 5:
            warnings.append(f"{tag}: {r['truncated_pct']:.0f}% truncated - raise max_tokens")
        if r["unparsed_pct"] > 5:
            warnings.append(f"{tag}: {r['unparsed_pct']:.0f}% unparsed answers - inspect raw outputs")
    if n_err:
        warnings.append(f"{n_err} jobs ended in API errors and are excluded; re-run ijoin.run to retry them")

    plot_path = out / "paired_accuracy.png"
    if not t.empty:
        plot(t, plot_path)

    cols = ["model", "mode", "pair_type", "split", "pairs", "acc_low", "acc_high", "gap_pts", "ci_lo", "ci_hi",
            "low_only", "high_only", "mcnemar_p", "holm_p", "passes"]
    eff_cols = ["model", "mode", "pair_type", "split", "out_tok_low", "out_tok_high", "unparsed_pct", "truncated_pct"]
    logit_lines = []
    for pt, cl in clogits.items():
        logit_lines.append(
            f"- **{pt}** (per doubling of {METRIC[pt]}): " +
            (f"odds ratio **{cl['odds_ratio_per_doubling_M']:.2f}** (95% CI {cl['ci'][0]:.2f}-{cl['ci'][1]:.2f}, "
             f"p = {cl['p']:.2g}, {cl['informative_pairs']} informative pair-cells)" +
             (f"; resampling whole pairs: 95% CI {cl['pair_ci'][0]:.2f}-{cl['pair_ci'][1]:.2f}, "
              f"p = {cl['pair_p']:.2g} ({cl['pair_boots']} resamples)" if cl.get("pair_ci") else "")
             if cl else "not enough discordant pairs"))
    lines = [
        "# Results", "", verdict_line, "",
        "## Paired accuracy (low-M twin vs high-M twin)",
        "Gap = acc_low - acc_high in percentage points, 95% bootstrap CI over pairs. "
        "low_only / high_only = discordant pairs. Holm correction within pair type. "
        "`split` breaks A-balanced pairs down by which side was the selective one in the low twin.", "",
        fmt(t[cols]) if not t.empty else "_none_", "",
        f"![paired accuracy]({plot_path.name})", "",
        "## Within-pair effect (conditional logit, all cells pooled)", "", *(logit_lines or ["_none_"]), "",
        "## Accuracy against a constant guess", "",
        "A model that reads the data should beat the best constant guess; the most common answer shows whether it "
        "mostly repeats one number.", "", fmt(guess), "",
        "## Effort and output health", "", fmt(t[eff_cols]) if not t.empty else "_none_", "",
        "## Accuracy by query template (%)", "", fmt(by_template), "",
        "## What wrong answers look like",
        "Share of wrong answers equal to a shortcut (drop_city / drop_second_filter = one filter ignored; "
        "rows_not_distinct = counted rows instead of customers); over_pct = answer too large.", "",
        fmt(errs), "",
        "## Warnings", "", *(f"- {w}" for w in warnings or ["none"]),
    ]
    (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:4]))
    print(t[cols].to_string(index=False) if not t.empty else "no paired results")
    print(f"\nfull report: {out / 'summary.md'}")


if __name__ == "__main__":
    main()

"""Paper and slide figures from the analysis outputs (run ijoin.analyze and ijoin.tokens first).

    python -m ijoin.figures --out paper/figures
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

# Validated categorical slots 1-3 (dataviz reference palette); shapes carry identity too.
SERIES = {"pilot": ("#2a78d6", "o", "Pilot"), "A-balanced": ("#eb6834", "s", "A-balanced"),
          "B-swap": ("#1baf7a", "^", "B-swap")}
INK, MUTED, GRID = "#1d2433", "#5b6475", "#e4e6ea"
SHORT = {"Qwen/Qwen2.5-14B-Instruct": "Qwen2.5-14B", "microsoft/phi-4": "Phi-4",
         "Qwen/Qwen2.5-72B-Instruct-AWQ": "Qwen2.5-72B", "Qwen/Qwen3-32B": "Qwen3-32B",
         "microsoft/Phi-4-reasoning": "Phi-4-reas.", "claude-sonnet-5-5": "Sonnet 5.5",
         "claude-haiku-5-5": "Haiku 5.5"}
MODE = {"cot": "step", "direct": "direct"}


def style(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=7, length=0)
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)


def label(model, mode):
    m = MODE[mode]
    if model in ("Qwen/Qwen3-32B", "claude-sonnet-5-5", "claude-haiku-5-5") and mode == "cot":
        m = "thinking"
    return f"{SHORT.get(model, model)}, {m}"


def gaps_figure(pilot_csv, balance_csv, path):
    p = pd.read_csv(pilot_csv)
    b = pd.read_csv(balance_csv)
    p = p[(p["split"] == "all") & (p["pair_type"] == "A")].assign(series="pilot")
    b = b[b["split"] == "all"].assign(series=lambda d: d["pair_type"])
    d = pd.concat([p, b])
    order = (p.assign(k=p["model"].map(list(SHORT).index)).sort_values(["k", "mode"], ascending=[False, True]))
    cells = [(r.model, r.mode) for r in order.itertuples()]
    fig, ax = plt.subplots(figsize=(3.3, 3.4))
    offsets = {"pilot": 0.22, "A-balanced": 0.0, "B-swap": -0.22}
    for s, (colour, marker, name) in SERIES.items():
        g = d[d["series"] == s]
        ys, xs, lo, hi = [], [], [], []
        for y, (m, md) in enumerate(cells):
            row = g[(g["model"] == m) & (g["mode"] == md)]
            if row.empty:
                continue
            r = row.iloc[0]
            ys.append(y + offsets[s]); xs.append(r.gap_pts); lo.append(r.gap_pts - r.ci_lo); hi.append(r.ci_hi - r.gap_pts)
        ax.errorbar(xs, ys, xerr=[lo, hi], fmt=marker, color=colour, ms=4.5, elinewidth=1.2, capsize=0,
                    mec="white", mew=0.6, label=name)
    ax.axvline(0, color=MUTED, linewidth=0.8)
    ax.set_yticks(range(len(cells)), [label(m, md) for m, md in cells], color=INK)
    ax.set_xlabel("Accuracy gap, low − high twin (points)", fontsize=7, color=MUTED)
    style(ax)
    ax.legend(fontsize=7, frameon=False, loc="lower center", bbox_to_anchor=(0.35, 1.0), ncol=3,
              handletextpad=0.3, columnspacing=1.0)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(path.with_suffix(f".{ext}"), dpi=220)
    plt.close(fig)


def tokens_figure(tokens_csv, path):
    t = pd.read_csv(tokens_csv)
    keep = [("claude-sonnet-5-5", "direct"), ("claude-sonnet-5-5", "cot"), ("claude-haiku-5-5", "cot"),
            ("Qwen/Qwen2.5-72B-Instruct-AWQ", "cot"), ("Qwen/Qwen3-32B", "cot"), ("microsoft/Phi-4-reasoning", "cot")]
    cells = keep[::-1]
    fig, ax = plt.subplots(figsize=(3.3, 2.4))
    for s, off in (("A-balanced", 0.14), ("B-swap", -0.14)):
        colour, marker, name = SERIES[s]
        ys, xs, lo, hi = [], [], [], []
        for y, (m, md) in enumerate(cells):
            row = t[(t["model"] == m) & (t["mode"] == md) & (t["family"] == s)]
            if row.empty:
                continue
            r = row.iloc[0]
            ys.append(y + off); xs.append(r.ratio); lo.append(r.ratio - r.ci_lo); hi.append(r.ci_hi - r.ratio)
        ax.errorbar(xs, ys, xerr=[lo, hi], fmt=marker, color=colour, ms=4.5, elinewidth=1.2, capsize=0,
                    mec="white", mew=0.6, label=name)
    ax.axvline(1, color=MUTED, linewidth=0.8)
    ax.set_xscale("log", base=2)
    ax.set_xticks([1, 1.25, 1.5, 2], ["1", "1.25", "1.5", "2"])
    ax.set_yticks(range(len(cells)), [label(m, md) for m, md in cells], color=INK)
    ax.set_xlabel("Output tokens, high twin / low twin", fontsize=7, color=MUTED)
    style(ax)
    ax.legend(fontsize=7, frameon=False, loc="lower center", bbox_to_anchor=(0.35, 1.0), ncol=3,
              handletextpad=0.3, columnspacing=1.0)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(path.with_suffix(f".{ext}"), dpi=220)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pilot", default="results/local/paired_results.csv")
    ap.add_argument("--balance", default="results/balance/paired_results.csv")
    ap.add_argument("--tokens", default="results/tokens/token_ratios.csv")
    ap.add_argument("--out", default="paper/figures")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    gaps_figure(args.pilot, args.balance, out / "fig_gaps")
    tokens_figure(args.tokens, out / "fig_tokens")
    print(f"figures -> {out}")


if __name__ == "__main__":
    main()

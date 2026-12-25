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


def materialize_figure(path, instances="data/materialize/materialize.jsonl", responses="results/materialize/*.jsonl"):
    """Accuracy per model with the full tables, the pushed-down table and the size-matched random table."""
    from .materialize import load

    d = load(instances, responses)
    acc = d.groupby(["cell", "condition"])["y"].mean().unstack() * 100
    names = {"Qwen2.5-72B-Instruct-AWQ": "Qwen2.5-72B", "phi-4": "Phi-4", "gemma-3-27b-it-quantized.w4a16": "Gemma-3-27B",
             "llama-3.3-70b-instruct-awq": "Llama-3.3-70B", "Qwen3-32B-AWQ": "Qwen3-32B, thinking",
             "Phi-4-reasoning": "Phi-4-reasoning"}
    acc = acc.loc[[c for c in names if c in acc.index]].iloc[::-1]
    # gray = baseline context (not a categorical slot); the two conditions use validated slots 1-2
    cond = {"full": ("#8a93a3", "o", "Full tables"), "pushdown": (SERIES["pilot"][0], "D", "Pushdown"),
            "random": (SERIES["A-balanced"][0], "s", "Random, same size")}
    fig, ax = plt.subplots(figsize=(3.3, 2.3))
    ys = range(len(acc))
    for y, (_, r) in zip(ys, acc.iterrows()):
        ax.plot([r["full"], max(r["pushdown"], r["random"])], [y, y], color=GRID, linewidth=2.2, zorder=1)
    for c, off in (("full", 0.0), ("pushdown", 0.13), ("random", -0.13)):
        colour, marker, name = cond[c]
        ax.scatter(acc[c], [y + off for y in ys], color=colour, marker=marker, s=22, edgecolors="white",
                   linewidths=0.6, zorder=3, label=name)
    ax.set_yticks(list(ys), [names[c] for c in acc.index], color=INK)
    ax.set_xlim(25, 101)
    ax.set_xlabel("Accuracy (%)", fontsize=7, color=MUTED)
    style(ax)
    ax.legend(fontsize=7, frameon=False, loc="lower center", bbox_to_anchor=(0.3, 1.0), ncol=3,
              handletextpad=0.2, columnspacing=0.9)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(path.with_suffix(f".{ext}"), dpi=220)
    plt.close(fig)


def dose_figure(bands_csv, path):
    """Pooled A-balanced twin gap per band of the M_min ratio, with 95% pair-bootstrap intervals."""
    d = pd.read_csv(bands_csv)
    d = d[d["cell"] == "pooled"].sort_values("median_ratio")
    colour, marker, _ = SERIES["A-balanced"]
    fig, ax = plt.subplots(figsize=(3.3, 1.9))
    ax.axhline(0, color=MUTED, linewidth=0.8)
    ax.plot(d["median_ratio"], d["gap_pts"], color=colour, linewidth=1.2, zorder=2)
    ax.errorbar(d["median_ratio"], d["gap_pts"], yerr=[d["gap_pts"] - d["ci_lo"], d["ci_hi"] - d["gap_pts"]],
                fmt=marker, color=colour, ms=5, elinewidth=1.2, capsize=0, mec="white", mew=0.6, zorder=3)
    for r in d.itertuples():
        ax.annotate(f"{r.gap_pts:+.1f}".replace("-", "−"),(r.median_ratio, r.gap_pts), xytext=(6, 0), textcoords="offset points",
                    fontsize=6.5, color=INK, va="center")
    ax.set_xscale("log", base=2)
    ticks = list(d["median_ratio"])
    ax.set_xticks(ticks, [f"{t:.1f}" for t in ticks])
    ax.minorticks_off()
    ax.set_xlim(ticks[0] / 1.15, ticks[-1] * 1.25)
    ax.set_ylim(min(-8, d["ci_lo"].min() - 1), d["ci_hi"].max() + 1.5)
    ax.set_xlabel("$M_{\\min}$ ratio, high / low twin (band median, log scale)", fontsize=7, color=MUTED)
    ax.set_ylabel("Gap, low − high (points)", fontsize=7, color=MUTED)
    style(ax)
    ax.spines["left"].set_visible(False)
    ax.grid(axis="x", visible=False)
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(path.with_suffix(f".{ext}"), dpi=220)
    plt.close(fig)


def budget_figure(budget_csv, path):
    """Twin gap against the thinking cap, shop and school; filled markers: within-pair OR with p < .05."""
    b = pd.read_csv(budget_csv)
    order = ["b500", "b1000", "b2000", "b3000", "b4000", "uncapped"]
    xl = {"b500": ".5k", "b1000": "1k", "b2000": "2k", "b3000": "3k", "b4000": "4k", "uncapped": "none"}
    doms = (("shop", "Shop"), ("school", "School"))
    ncaps = [b[b["budget_set"] == d]["budget"].nunique() for d, _ in doms]
    fig, axes = plt.subplots(1, 2, figsize=(3.3, 1.8), sharey=True, gridspec_kw={"width_ratios": ncaps})
    for ax, (dom, title) in zip(axes, doms):
        g = b[b["budget_set"] == dom]
        caps = [c for c in order if c in set(g["budget"])]
        ax.axhline(0, color=MUTED, linewidth=0.8)
        for fam in ("A-balanced", "B-swap"):
            colour, marker, name = SERIES[fam]
            f = g[g["pair_type"] == fam].set_index("budget").loc[caps]
            x = range(len(caps))
            ax.plot(x, f["gap_pts"], color=colour, linewidth=1.2, zorder=2, solid_capstyle="round")
            sig = (f["p"] < 0.05).to_numpy()
            xs = list(x)
            ax.scatter([i for i in xs if sig[i]], f["gap_pts"][sig], marker=marker, s=26, color=colour,
                       edgecolors="white", linewidths=0.6, zorder=3, label=name)
            ax.scatter([i for i in xs if not sig[i]], f["gap_pts"][~sig], marker=marker, s=24, color="white",
                       edgecolors=colour, linewidths=1.1, zorder=3)
        ax.set_xticks(range(len(caps)), [xl[c] for c in caps])
        ax.set_xlim(-0.5, len(caps) - 0.5)
        ax.set_title(title, fontsize=7.5, color=INK, pad=2)
        style(ax)
        ax.spines["left"].set_visible(False)
        ax.grid(axis="x", visible=False)
        ax.grid(axis="y", color=GRID, linewidth=0.6)
    axes[0].set_ylabel("Gap, low − high (points)", fontsize=7, color=MUTED)
    fig.legend(*axes[0].get_legend_handles_labels(), fontsize=7, frameon=False, loc="upper center",
               ncol=2, handletextpad=0.3, columnspacing=1.2, bbox_to_anchor=(0.55, 1.0))
    fig.tight_layout(w_pad=0.8, rect=(0, 0.07, 1, 0.9))
    fig.text(0.55, 0.02, "Thinking cap (tokens)", fontsize=7, color=MUTED, ha="center", va="bottom")
    for ext in ("pdf", "png"):
        fig.savefig(path.with_suffix(f".{ext}"), dpi=220)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pilot", default="results/local/paired_results.csv")
    ap.add_argument("--balance", default="results/balance/paired_results.csv")
    ap.add_argument("--tokens", default="results/tokens/token_ratios.csv")
    ap.add_argument("--dose", default="results/pooled/dose_bands.csv")
    ap.add_argument("--budget", default="results/pooled/budget.csv")
    ap.add_argument("--out", default="paper/figures")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    gaps_figure(args.pilot, args.balance, out / "fig_gaps")
    tokens_figure(args.tokens, out / "fig_tokens")
    materialize_figure(out / "fig_materialize")
    dose_figure(args.dose, out / "fig_dose")
    budget_figure(args.budget, out / "fig_budget")
    print(f"figures -> {out}")


if __name__ == "__main__":
    main()

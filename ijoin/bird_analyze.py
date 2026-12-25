"""Analysis of the BIRD real-data check (instances from ijoin.bird).

Observational, not paired: one logistic regression of correctness on the log of an
intermediate-size measure, controlling for input size (tokens, rows), number of tables and answer
size, with a fixed effect per model-mode cell and standard errors clustered by BIRD question
(each question has several context databases and several model-mode cells). The question is
whether intermediate size predicts errors *beyond* input size.

    python -m ijoin.bird_analyze --instances data/bird/bird.jsonl --responses "results/bird/*.jsonl" --outdir results/bird
"""
from __future__ import annotations

import argparse
import glob
import math
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from .run import load_jsonl

CONTROLS = "l_tokens + l_rows + C(k) + l_answer"


def load(instances, responses):
    inst = pd.DataFrame(load_jsonl(instances))
    paths = sorted(glob.glob(responses)) or [responses]
    resp = pd.DataFrame([r for p in paths for r in load_jsonl(p)])
    resp["ok"] = resp["error"].isna() if "error" in resp else True
    resp = resp.sort_values(["ok", "timestamp"]).groupby(["model", "mode", "instance_id"]).tail(1)
    resp = resp[resp["ok"]]
    keep = ["instance_id", "pair_id", "schema", "k", "answer", "M_min", "M_surface", "M_max", "join_out",
            "n_tokens", "n_rows", "difficulty"]
    df = resp.drop(columns=[c for c in keep if c in resp and c != "instance_id"]).merge(inst[keep], on="instance_id")
    df["cell"] = df["model"].str.split("/").str[-1] + " | " + df["mode"]
    df["y"] = df["correct"].astype(int)
    for col, name in (("M_min", "l_mmin"), ("M_surface", "l_msurf"), ("n_tokens", "l_tokens"), ("n_rows", "l_rows")):
        df[name] = np.log2(df[col].clip(lower=1))
    df["l_answer"] = np.log2(df["answer"] + 1)
    nm = near_miss_counts(load_jsonl(instances))
    df["near_miss"] = df["instance_id"].map(nm)
    df["l_nearmiss"] = np.log2(df["near_miss"] + 1)
    return df


def near_miss_counts(instances) -> dict:
    """Near-miss rows per context database (ijoin.bird.near_miss), recomputed from the shown tables."""
    from .bird import context_db, near_miss, parse
    out = {}
    for inst in instances:
        p = parse(inst["sql"])
        out[inst["instance_id"]] = near_miss(context_db(inst["tables"]), p)
    return out


def fit(df, term, extra=""):
    f = f"y ~ {term} + {CONTROLS}{extra} + C(cell)"
    res = smf.logit(f, data=df).fit(disp=False, cov_type="cluster",
                                    cov_kwds={"groups": pd.factorize(df["pair_id"])[0]}, maxiter=200)
    b, se = res.params[term], res.bse[term]
    return {"term": term, "formula": f, "OR_per_doubling": math.exp(b), "ci_lo": math.exp(b - 1.96 * se),
            "ci_hi": math.exp(b + 1.96 * se), "p": res.pvalues[term], "n": int(res.nobs),
            "OR_tokens": math.exp(res.params["l_tokens"]), "p_tokens": res.pvalues["l_tokens"]}


WITHIN = ["l_tokens", "l_answer"]  # rows dropped: within a question, log rows and log tokens correlate 0.99


def within_question(df, terms=("l_mmin",), n_boot=1000, seed=0):
    """Conditional logit within (question x model-mode): compares the two context databases of the same
    question, so question difficulty, schema and number of tables drop out. CI by resampling whole questions."""
    from statsmodels.discrete.conditional_models import ConditionalLogit
    cols = list(terms) + WITHIN

    def fit_one(d):
        g = d["pair_id"].astype(str) + "|" + d["cell"]
        keep = d.groupby(g)["y"].transform("nunique") > 1  # only discordant groups carry information
        d, g = d[keep], g[keep]
        res = ConditionalLogit(d["y"].to_numpy(), d[cols].to_numpy(), groups=pd.factorize(g)[0]).fit(disp=False)
        return np.asarray(res.params), int(pd.Series(g).nunique())

    b, n_groups = fit_one(df)
    rng = np.random.default_rng(seed)
    qs = df["pair_id"].unique()
    by_q = {q: d for q, d in df.groupby("pair_id")}
    boot = []
    for _ in range(n_boot):
        pick = rng.choice(qs, size=len(qs), replace=True)
        d = pd.concat([by_q[q].assign(pair_id=f"{q}#{i}") for i, q in enumerate(pick)])
        try:
            boot.append(fit_one(d)[0])
        except Exception:  # degenerate resample
            continue
    boot = np.array(boot)
    out = []
    for j, t in enumerate(terms):
        lo, hi = np.percentile(boot[:, j], [2.5, 97.5])
        p = 2 * min((boot[:, j] >= 0).mean(), (boot[:, j] <= 0).mean())
        out.append({"scope": "within question", "term": t, "formula": f"clogit y ~ {' + '.join(cols)} | question x cell",
                    "OR_per_doubling": math.exp(b[j]), "ci_lo": math.exp(lo), "ci_hi": math.exp(hi),
                    "p": max(p, 1 / len(boot)), "n": n_groups, "OR_tokens": math.exp(b[len(terms)]),
                    "p_tokens": np.nan})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--instances", default="data/bird/bird.jsonl")
    ap.add_argument("--responses", default="results/bird/*.jsonl")
    ap.add_argument("--outdir", default="results/bird")
    ap.add_argument("--boot", type=int, default=1000, help="question resamples for the within-question CI")
    args = ap.parse_args()
    df = load(args.instances, args.responses)
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)

    acc = df.groupby("cell").agg(n=("y", "size"), acc=("y", "mean"), unparsed=("pred", lambda s: s.isna().mean()))
    rows = []
    for scope, d in [("all cells", df)] + [(c, g) for c, g in df.groupby("cell")]:
        if d["y"].nunique() < 2 or d["y"].mean() > 0.97 or d["y"].mean() < 0.03:
            continue
        for term in ("l_mmin", "l_msurf"):
            try:
                r = fit(d, term) if scope == "all cells" else fit(d.assign(cell="one"), term)
            except Exception as e:  # separation, singular design in a small cell
                r = {"term": term, "error": str(e)[:80]}
            rows.append({"scope": scope, **r})
        if scope == "all cells":  # joint model: report both terms
            rows.append({"scope": "all cells, joint", **fit(d, "l_mmin", " + l_msurf")})
            rows.append({"scope": "all cells, joint", **fit(d, "l_msurf", " + l_mmin")})
    # added 27 Nov 2026 after a mock review (not pre-registered): control for near-miss rows
    rows.append({"scope": "all cells, + near-miss", **fit(df, "l_mmin", " + l_nearmiss")})
    rows.append({"scope": "all cells, + near-miss", **fit(df, "l_nearmiss", " + l_mmin")})
    rows += within_question(df, ("l_mmin",), n_boot=args.boot)
    rows += within_question(df, ("l_msurf",), n_boot=args.boot)
    rows += within_question(df, ("l_mmin", "l_msurf"), n_boot=args.boot)
    for r in within_question(df, ("l_mmin", "l_nearmiss"), n_boot=args.boot):
        rows.append({**r, "scope": "within question, + near-miss"})
    t = pd.DataFrame(rows)
    t.to_csv(out / "bird_regressions.csv", index=False)
    lines = ["# BIRD real-data check", "",
             f"{df['pair_id'].nunique()} questions, {df['instance_id'].nunique()} context databases, "
             f"{len(df)} responses. Logistic regression with controls `{CONTROLS}` and a model-mode fixed effect; "
             "SE clustered by question. OR < 1: larger intermediate state, lower accuracy, beyond input size. "
             "'within question' rows: conditional logit comparing the two context databases of the same question "
             "within each model-mode cell (controls log tokens, log answer; n = informative question-cell groups; "
             "CI and p from resampling whole questions).", "",
             "## Accuracy by cell", "", acc.to_markdown(floatfmt=".3f"), "",
             "## Regressions", "", t.drop(columns=["formula"], errors="ignore").to_markdown(index=False, floatfmt=".3g"), ""]
    (out / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

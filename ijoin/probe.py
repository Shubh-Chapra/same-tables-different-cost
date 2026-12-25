"""Probing (H4): is "this order row belongs to the join result" linearly decodable from an open model's
hidden states, and is it less decodable on the high-state twin?

A causal model can only represent filter membership at a row if it has already read the filters, so the
probing prompt puts the question FIRST, then the two dimension tables, then orders (fact rows last):

    Question: How many orders were placed by customers whose city is X for products whose category is Y?
    customers | products | orders

At the last token of every order row we read the residual stream at a few layers and fit linear probes
(L2 logistic regression, class-balanced, 5 folds split by PAIR so twins never straddle train and test) for

    c      the order's customer has city X               (one lookup)
    p      the order's product has category Y            (one lookup)
    both   c and p: the row is in the join result        (two lookups; what the answer counts)
    control  a fixed random bit of the order ID          (Hewitt & Liang control task: lexical memorisation)

Layer 0 (embeddings) is the shuffled-baseline: the IDs are re-drawn in every instance, so membership is not
decodable from token identity alone. The same job records the model's direct answer to the probing prompt.

    python -m ijoin.probe run --model Qwen/Qwen2.5-7B-Instruct \
        --instances data/pilot/instances.jsonl,data/balance/a_balanced.jsonl --out results/probe/qwen7b
    python -m ijoin.probe analyze --dir results/probe/qwen7b
"""
from __future__ import annotations

import argparse
import json
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

from .prompts import MODE_INSTRUCTIONS, parse_answer, render_table
from .run import load_jsonl

LABELS = ("c", "p", "both", "control")
PROBE_ORDER = ["customers", "products", "orders"]


def probe_prompt(inst: dict) -> str:
    tables = "\n\n".join(render_table(n, inst["tables"][n]) for n in PROBE_ORDER)
    return ("You are given a small relational database with 3 tables. Read the question first, then the data.\n\n"
            f"Question: {inst['question']}\n\n{tables}\n\n{MODE_INSTRUCTIONS['direct']}")


def row_labels(inst: dict) -> pd.DataFrame:
    city, cat = inst["filters"]["customers"][1], inst["filters"]["products"][1]
    c, p, o = (inst["tables"][n] for n in ("customers", "products", "orders"))
    cc, pc, oc = c["columns"], p["columns"], o["columns"]
    in_c = {r[cc.index("cust_id")] for r in c["rows"] if r[cc.index("city")] == city}
    in_p = {r[pc.index("prod_id")] for r in p["rows"] if r[pc.index("category")] == cat}
    rows = []
    for i, r in enumerate(o["rows"]):
        oid = r[oc.index("order_id")]
        lc, lp = r[oc.index("cust_id")] in in_c, r[oc.index("prod_id")] in in_p
        rows.append({"row": i, "order_id": oid, "c": int(lc), "p": int(lp), "both": int(lc and lp),
                     "control": zlib.crc32(f"ctl:{oid}".encode()) & 1})
    return pd.DataFrame(rows)


def row_end_chars(text: str, inst: dict) -> list[int]:
    """Character index of the closing '|' of every orders row inside `text`."""
    block = render_table("orders", inst["tables"]["orders"])
    start = text.index(block)
    lines = block.split("\n")
    pos, out = start, []
    for k, line in enumerate(lines):
        if k >= 3:  # header, column names, separator
            out.append(pos + len(line) - 1)
        pos += len(line) + 1
    return out


def token_at(offsets, char_idx: int) -> int:
    for t, (a, b) in enumerate(offsets):
        if a <= char_idx < b:
            return t
    raise ValueError(f"no token covers char {char_idx}")


# ---------------------------------------------------------------- extraction (GPU, cluster)

def extract(args):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    insts = [i for path in args.instances.split(",") for i in load_jsonl(path)
             if i.get("schema", "chain3") == "chain3" and i["pair_type"] in ("A", "A-balanced")]
    if args.limit:
        keep = sorted({i["pair_id"] for i in insts})[: args.limit]
        insts = [i for i in insts if i["pair_id"] in keep]
    tok = AutoTokenizer.from_pretrained(args.model)
    # no device_map: that needs `accelerate`, which the cluster env does not have
    model = AutoModelForCausalLM.from_pretrained(args.model, torch_dtype=torch.bfloat16).to("cuda")
    model.eval()
    n_layers = model.config.num_hidden_layers
    layers = sorted({int(round(x)) for x in np.linspace(0, n_layers, args.n_layers)})
    print(f"{args.model}: {n_layers} layers, probing {layers}; {len(insts)} instances", flush=True)
    feats = {L: [] for L in layers}
    meta, behaviour = [], []
    with torch.no_grad():
        for n, inst in enumerate(insts):
            msgs = [{"role": "user", "content": probe_prompt(inst)}]
            text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            enc = tok(text, return_offsets_mapping=True, add_special_tokens=False)
            pos = [token_at(enc["offset_mapping"], ch) for ch in row_end_chars(text, inst)]
            ids = torch.tensor([enc["input_ids"]], device="cuda")
            out = model(ids, output_hidden_states=True)
            idx = torch.tensor(pos, device="cuda")
            for L in layers:
                feats[L].append(out.hidden_states[L][0, idx].float().cpu().numpy().astype(np.float16))
            gen = model.generate(ids, max_new_tokens=12, do_sample=False, pad_token_id=tok.eos_token_id)
            reply = tok.decode(gen[0, ids.shape[1]:], skip_special_tokens=True)
            pred = parse_answer(reply, "direct")
            lab = row_labels(inst)
            lab.insert(0, "instance_id", inst["instance_id"])
            lab.insert(1, "pair_id", inst["pair_id"])
            lab.insert(2, "twin", inst["twin"])
            lab.insert(3, "set", "pilot" if inst["pair_type"] == "A" else "a_balanced")
            meta.append(lab)
            behaviour.append({"instance_id": inst["instance_id"], "pair_id": inst["pair_id"], "twin": inst["twin"],
                              "set": lab["set"].iloc[0], "answer": inst["answer"], "pred": pred,
                              "correct": pred == inst["answer"], "reply": reply, "n_prompt_tokens": ids.shape[1],
                              "M_min": inst["M_min"], "M_surface": inst["M_surface"]})
            if n % 50 == 0:
                print(f"  {n}/{len(insts)}", flush=True)
    del model
    torch.cuda.empty_cache()
    return {L: np.concatenate(v) for L, v in feats.items()}, pd.concat(meta, ignore_index=True), pd.DataFrame(behaviour)


# ---------------------------------------------------------------- probes

def fit_logreg(X, y, l2=1e-2, iters=200):
    """L2 logistic regression with class-balanced weights; X already standardised. torch on GPU if
    available, else scipy (same objective). Returns (w, b)."""
    pos = y.mean()
    sw = np.where(y == 1, 0.5 / max(pos, 1e-6), 0.5 / max(1 - pos, 1e-6))
    try:
        import torch
        dev = "cuda" if torch.cuda.is_available() else "cpu"
        Xt = torch.tensor(X, dtype=torch.float32, device=dev)
        yt = torch.tensor(y, dtype=torch.float32, device=dev)
        st = torch.tensor(sw, dtype=torch.float32, device=dev)
        w = torch.zeros(X.shape[1], device=dev, requires_grad=True)
        b = torch.zeros(1, device=dev, requires_grad=True)
        opt = torch.optim.LBFGS([w, b], max_iter=iters, line_search_fn="strong_wolfe")

        def closure():
            opt.zero_grad()
            z = Xt @ w + b
            loss = (st * torch.nn.functional.binary_cross_entropy_with_logits(z, yt, reduction="none")).mean() \
                + l2 * (w * w).sum()
            loss.backward()
            return loss
        opt.step(closure)
        return w.detach().cpu().numpy(), float(b.item())
    except ImportError:
        from scipy.optimize import minimize
        from scipy.special import expit

        def f(theta):
            w, b = theta[:-1], theta[-1]
            z = X @ w + b
            pz = expit(z)
            loss = np.mean(sw * (np.logaddexp(0, z) - y * z)) + l2 * w @ w
            g = sw * (pz - y) / len(y)
            return loss, np.concatenate([X.T @ g + 2 * l2 * w, [g.sum()]])
        th = minimize(f, np.zeros(X.shape[1] + 1), jac=True, method="L-BFGS-B", options={"maxiter": iters}).x
        return th[:-1], th[-1]


def auc(y, s):
    y, s = np.asarray(y), np.asarray(s)
    n1, n0 = y.sum(), len(y) - y.sum()
    if n1 == 0 or n0 == 0:
        return np.nan
    r = pd.Series(s).rank().to_numpy()
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def train(feats: dict, meta: pd.DataFrame, folds=5, seed=0) -> pd.DataFrame:
    """Out-of-fold probe scores for every (layer, label), folds split by pair."""
    rng = np.random.default_rng(seed)
    pairs = meta["pair_id"].unique()
    fold_of = dict(zip(pairs, rng.permutation(len(pairs)) % folds))
    fold = meta["pair_id"].map(fold_of).to_numpy()
    scores = meta.copy()
    for L, X in feats.items():
        X = X.astype(np.float32)
        for lab in LABELS:
            y = meta[lab].to_numpy().astype(np.float32)
            s = np.zeros(len(y), dtype=np.float32)
            for k in range(folds):
                tr, te = fold != k, fold == k
                mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-4
                w, b = fit_logreg((X[tr] - mu) / sd, y[tr])
                s[te] = ((X[te] - mu) / sd) @ w + b
            scores[f"{lab}_L{L}"] = s
            print(f"  layer {L:3d} {lab:8s} AUC={auc(y, s):.3f}", flush=True)
    return scores


def run(args):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    feats, meta, beh = extract(args)
    beh.to_csv(out / "behaviour.csv", index=False)
    if args.save_features:
        np.savez_compressed(out / "features.npz", **{f"L{L}": X for L, X in feats.items()})
    scores = train(feats, meta)
    scores.to_csv(out / "scores.csv.gz", index=False)
    print(f"wrote {out}/scores.csv.gz and behaviour.csv")


# ---------------------------------------------------------------- analysis (laptop)

def analyze(args):
    from scipy.stats import wilcoxon
    d = Path(args.dir)
    sc = pd.read_csv(d / "scores.csv.gz")
    beh = pd.read_csv(d / "behaviour.csv")
    layers = sorted({int(c.split("_L")[1]) for c in sc.columns if "_L" in c})
    rows = []
    for L in layers:
        for lab in LABELS:
            col = f"{lab}_L{L}"
            r = {"layer": L, "label": lab, "auc_all": auc(sc[lab], sc[col])}
            for tw in ("low", "high"):
                g = sc[sc["twin"] == tw]
                r[f"auc_{tw}"] = auc(g[lab], g[col])
            rows.append(r)
    t = pd.DataFrame(rows)
    best = {lab: int(t[t["label"] == lab].sort_values("auc_all").iloc[-1]["layer"]) for lab in LABELS}

    # per-instance AUC of the join-membership probe, paired low vs high
    pair_rows = []
    for lab in ("both", "c", "p"):
        col = f"{lab}_L{best['both']}"
        per = sc.groupby(["pair_id", "twin", "set"])[[lab, col]].apply(
            lambda g: auc(g[lab], g[col])).rename("auc").reset_index()
        w = per.pivot_table(index=["pair_id", "set"], columns="twin", values="auc").dropna()
        for st, g in list(w.groupby(level="set")) + [("all", w)]:
            diff = g["low"] - g["high"]
            p = wilcoxon(g["low"], g["high"]).pvalue if len(g) > 5 and diff.abs().sum() > 0 else np.nan
            pair_rows.append({"label": lab, "layer": best["both"], "set": st, "pairs": len(g),
                              "auc_low": g["low"].mean(), "auc_high": g["high"].mean(),
                              "diff_low_minus_high": diff.mean(), "wilcoxon_p": p})
    pt = pd.DataFrame(pair_rows)

    # how the join probe scores near-miss rows (match one filter only) on each twin
    col = f"both_L{best['both']}"
    sc["kind"] = np.select([sc["both"] == 1, (sc["c"] + sc["p"]) == 1], ["join row", "near-miss"], "no match")
    nm = sc.groupby(["twin", "kind"])[col].agg(["mean", "size"]).reset_index()
    # share of near-miss rows the probe ranks above the instance's weakest true join row. The primary test
    # is the a_balanced set, where both twins have the same number of near-miss rows; in the pilot set the
    # high twin has more of them, which by itself lowers the join probe's per-instance AUC.
    def leak(g):
        j = g.loc[g["both"] == 1, col]
        n = g.loc[(g["c"] + g["p"]) == 1, col]
        return (n > j.min()).mean() if len(j) and len(n) else np.nan
    lk = sc.groupby(["pair_id", "twin", "set"])[["both", "c", "p", col]].apply(leak).rename("share").reset_index()
    lk_s = lk.pivot_table(index="set", columns="twin", values="share", aggfunc="mean")

    acc = beh.groupby(["set", "twin"])["correct"].mean().unstack()
    lines = [f"# Probing: {args.dir}", "",
             "Out-of-fold AUC of linear probes at the last token of each order row (question-first prompt). "
             "`control` is a random bit of the order ID (selectivity baseline); layer 0 is the embedding baseline.", "",
             "## AUC by layer and label", "", t.to_markdown(index=False, floatfmt=".3f"), "",
             f"Best layer per label: {best}", "",
             "## Per-instance AUC at the best join-probe layer, low vs high twin (paired over pairs)", "",
             pt.to_markdown(index=False, floatfmt=".3f"), "",
             "## Join-probe score by row kind and twin", "", nm.to_markdown(index=False, floatfmt=".3f"), "",
             "Share of near-miss rows (one filter only) scored above the weakest true join row, by set and twin "
             "(primary: a_balanced, where near-miss counts are equal across twins):", "",
             lk_s.to_markdown(floatfmt=".3f"), "",
             "## Direct-answer accuracy on the probing prompt", "", acc.to_markdown(floatfmt=".3f"), ""]
    t.to_csv(d / "auc_by_layer.csv", index=False)
    pt.to_csv(d / "paired_auc.csv", index=False)
    (d / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--instances", default="data/pilot/instances.jsonl,data/balance/a_balanced.jsonl")
    r.add_argument("--out", required=True)
    r.add_argument("--n-layers", type=int, default=9, help="evenly spaced layers incl. embeddings and last")
    r.add_argument("--limit", type=int, default=0, help="only the first N pairs (smoke test)")
    r.add_argument("--save-features", action="store_true")
    a = sub.add_parser("analyze")
    a.add_argument("--dir", required=True)
    args = ap.parse_args()
    run(args) if args.cmd == "run" else analyze(args)


if __name__ == "__main__":
    main()

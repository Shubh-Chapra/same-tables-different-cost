"""Probe: does accuracy fall with the working state a query needs, at fixed table size?

Every table set gets two questions over the same rows:
  threshold  "How many customers placed at least k orders for products whose category is Y?"
             any strategy must keep one counter per customer with a Y order: state = S
  count      "How many orders are for products whose category is Y?"
             the same relevant rows, one counter: state = 1
S (customers with at least one Y order) varies across levels; the orders table always has
n_orders rows and the threshold answer stays in 1..4. Not a minimal-pair design: this only
checks whether the lever moves frontier models before matched pairs are built.

    python -m ijoin.probe_state --out data/probe/state.jsonl
"""
from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from pathlib import Path

import pandas as pd

from .generate import nonce_words, spread
from .prompts import build_prompt, count_tokens

QUESTIONS = {
    "threshold": "How many customers placed at least {k} orders for products whose category is {cat}?",
    "count": "How many orders are for products whose category is {cat}?",
}


def make_tables(rng, s, k, n_customers, n_products, n_target, n_orders, n_categories):
    used: set = set()
    cats = nonce_words(rng, n_categories, used)
    prod_ids = [f"P{i + 1:02d}" for i in range(n_products)]
    target = set(rng.sample(range(n_products), n_target))
    category = [cats[0] if i in target else None for i in range(n_products)]
    rest = spread(rng, cats[1:], n_products - n_target)
    category = [c if c is not None else rest.pop() for c in category]
    cust_ids = [f"C{i + 1:03d}" for i in range(n_customers)]

    chosen = rng.sample(range(n_customers), s)
    winners = rng.randint(1, min(4, s - 1)) if s > 1 else 1
    counts = [rng.randint(k, k + 2) for _ in range(winners)] + [rng.randint(1, k - 1) for _ in range(s - winners)]
    target_ids = [prod_ids[i] for i in sorted(target)]
    other_ids = [prod_ids[i] for i in range(n_products) if i not in target]
    rows = [(cust_ids[c], rng.choice(target_ids)) for c, n in zip(chosen, counts) for _ in range(n)]
    if len(rows) > n_orders:
        return None
    rows += [(rng.choice(cust_ids), rng.choice(other_ids)) for _ in range(n_orders - len(rows))]
    rng.shuffle(rows)
    orders = [[f"O{i + 1:03d}", c, p, rng.randint(1, 9)] for i, (c, p) in enumerate(rows)]
    products = [[pid, name, cat] for pid, name, cat in zip(prod_ids, nonce_words(rng, n_products, used), category)]
    tables = {"orders": {"columns": ["order_id", "cust_id", "prod_id", "qty"], "rows": orders},
              "products": {"columns": ["prod_id", "name", "category"], "rows": products}}
    return tables, cats[0], winners, len(rows) - (n_orders - sum(counts))


def gold(tables, cat, k):
    """Independent pandas recomputation of both answers."""
    o = pd.DataFrame(tables["orders"]["rows"], columns=tables["orders"]["columns"])
    p = pd.DataFrame(tables["products"]["rows"], columns=tables["products"]["columns"])
    j = o.merge(p, on="prod_id")
    hit = j[j["category"] == cat]
    per = hit.groupby("cust_id").size()
    return {"threshold": int((per >= k).sum()), "count": len(hit), "S": int(per.size)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--levels", default="2,4,8,16,32,64", help="values of S (customers with a target order)")
    ap.add_argument("--per-level", type=int, default=4, help="table sets per level")
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--orders", type=int, default=600)
    ap.add_argument("--seed", type=int, default=50)
    ap.add_argument("--out", default="data/probe/state.jsonl")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    insts = []
    for s in map(int, args.levels.split(",")):
        for j in range(args.per_level):
            built = make_tables(rng, s, args.k, n_customers=100, n_products=40, n_target=10,
                                n_orders=args.orders, n_categories=4)
            assert built is not None, f"S={s} does not fit in {args.orders} orders"
            tables, cat, winners, d_p = built
            g = gold(tables, cat, args.k)
            assert g["threshold"] == winners and g["count"] == d_p and g["S"] == s, (g, winners, d_p, s)
            for q in ("threshold", "count"):
                inst = {"instance_id": f"ST{s:02d}-{j}-{q}", "pair_id": f"ST{s:02d}-{j}", "twin": q,
                        "pair_type": "state-probe", "S": s, "k": args.k, "D_P": d_p,
                        "tables": tables, "table_order": ["orders", "products"],
                        "question": QUESTIONS[q].format(k=args.k, cat=cat), "answer": g[q]}
                inst["n_tokens"] = count_tokens(build_prompt(inst, "direct"))
                insts.append(inst)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for inst in insts:
            fh.write(json.dumps(inst) + "\n")
    th = [i for i in insts if i["twin"] == "threshold"]
    print(f"wrote {len(insts)} instances -> {out}")
    for s in sorted({i["S"] for i in th}):
        lv = [i for i in th if i["S"] == s]
        print(f"  S={s:3d}: D_P={[i['D_P'] for i in lv]} threshold answers={[i['answer'] for i in lv]} "
              f"tokens={lv[0]['n_tokens']}")
    print(f"  answer counts (threshold): {dict(sorted(Counter(i['answer'] for i in th).items()))}")


if __name__ == "__main__":
    main()

"""Generality sets: a second query type (SUM) and a second schema shape (4-table star).

Both start from an A-balanced near-miss pair (ijoin.generate_balance) and transform it so that
the twins still share every column's multiset of values, the question and the gold answer:

  sum    "What is the total qty of orders placed by customers whose city is X for products whose
         category is Y?"  The joined rows of both twins receive the same multiset of qty values
         (a sub-multiset of the original qty column); all other rows share the rest. The qty
         column's multiset is unchanged, and the answer is equal in both twins.
  star4  a fourth table, stores(store_id, name, region), joined from orders.store_id, and a third
         filter region = Z. The stores table is identical in both twins; orders.store_id has the
         same multiset. In each twin exactly k of the joined rows sit in other regions, so the
         answer is (joined rows - k) in both twins and dropping any filter changes it.

Plan cardinalities (M_min, M_surface, every left-deep plan) are recomputed by DuckDB on the new
instances and the pair is kept only if M_min(high) >= --min-ratio x M_min(low).

    python -m ijoin.generate_ext --kind sum   --pairs 150 --seed 40 --out data/ext/sum.jsonl
    python -m ijoin.generate_ext --kind star4 --pairs 150 --seed 41 --out data/ext/star4.jsonl
"""
from __future__ import annotations

import argparse
import copy
import json
import random
import statistics
from collections import Counter
from pathlib import Path

from .generate import Params, check_twins, degree_sequence, nonce_words
from .generate_balance import make_balance_pair
from .groundtruth import analyze
from .prompts import build_prompt, count_tokens

KINDS = ("sum", "star4")
FROM3 = ("FROM customers JOIN orders ON orders.cust_id = customers.cust_id "
         "JOIN products ON orders.prod_id = products.prod_id")
FROM4 = FROM3 + " JOIN stores ON orders.store_id = stores.store_id"


def joined_rows(inst: dict) -> list[int]:
    """Indices of order rows that satisfy the city and category filters (pure Python)."""
    city = inst["filters"]["customers"][1]
    cat = inst["filters"]["products"][1]
    c = inst["tables"]["customers"]
    p = inst["tables"]["products"]
    o = inst["tables"]["orders"]
    cc, pc = c["columns"], p["columns"]
    in_city = {r[cc.index("cust_id")] for r in c["rows"] if r[cc.index("city")] == city}
    in_cat = {r[pc.index("prod_id")] for r in p["rows"] if r[pc.index("category")] == cat}
    oc = o["columns"]
    return [i for i, r in enumerate(o["rows"])
            if r[oc.index("cust_id")] in in_city and r[oc.index("prod_id")] in in_cat]


def _finish(inst: dict) -> dict:
    inst.update(analyze(inst))
    prompt = build_prompt(inst, "direct")
    inst["n_chars"], inst["n_tokens"] = len(prompt), count_tokens(prompt)
    return inst


def to_sum(pair: list[dict], rng: random.Random, prefix: str) -> list[dict] | None:
    low, high = (copy.deepcopy(x) for x in pair)
    jl, jh = joined_rows(low), joined_rows(high)
    if len(jl) != len(jh) or not jl:
        return None
    qi = low["tables"]["orders"]["columns"].index("qty")
    qty = [r[qi] for r in low["tables"]["orders"]["rows"]]
    assert Counter(qty) == Counter(r[qi] for r in high["tables"]["orders"]["rows"])
    pos = rng.sample(range(len(qty)), len(jl))
    chosen = [qty[i] for i in pos]
    rest = [qty[i] for i in range(len(qty)) if i not in set(pos)]
    city, cat = low["filters"]["customers"][1], low["filters"]["products"][1]
    f1, f2 = f"customers.city = '{city}'", f"products.category = '{cat}'"
    sql = f"SELECT SUM(orders.qty) {FROM3} WHERE {f1} AND {f2}"
    shortcuts = {"drop_city": f"SELECT SUM(orders.qty) {FROM3} WHERE {f2}",
                 "drop_second_filter": f"SELECT SUM(orders.qty) {FROM3} WHERE {f1}",
                 "count_not_sum": f"SELECT COUNT(*) {FROM3} WHERE {f1} AND {f2}"}
    out = []
    for inst, J in ((low, jl), (high, jh)):
        a, b = chosen[:], rest[:]
        rng.shuffle(a)
        rng.shuffle(b)
        Jset = set(J)
        new = [a.pop() if i in Jset else b.pop() for i in range(len(qty))]
        for r, v in zip(inst["tables"]["orders"]["rows"], new):
            r[qi] = v
        inst.update({
            "instance_id": f"{prefix}{inst['instance_id']}", "pair_id": f"{prefix}{inst['pair_id']}",
            "template": "sum_qty", "query": "sum", "sql": sql, "shortcut_sql": shortcuts,
            "question": (f"What is the total qty of all orders placed by customers whose city is {city} "
                         f"for products whose category is {cat}?"),
        })
        out.append(_finish(inst))
    return out


def to_star(pair: list[dict], rng: random.Random, prefix: str, answer: int, n_stores: int = 8, n_regions: int = 3) -> list[dict] | None:
    low, high = (copy.deepcopy(x) for x in pair)
    jl, jh = joined_rows(low), joined_rows(high)
    t = len(jl)
    if t != len(jh) or t <= answer:
        return None
    n = len(low["tables"]["orders"]["rows"])
    used = {str(v) for inst in (low, high) for tb in inst["tables"].values() for r in tb["rows"] for v in r}
    regions = nonce_words(rng, n_regions, used)
    names = nonce_words(rng, n_stores, used)
    deg = degree_sequence(rng, n_stores, n, 1.0)
    ids = [f"S{i + 1:02d}" for i in range(n_stores)]
    # target-region stores: a subset covering roughly 35-65% of the orders
    order = list(range(n_stores))
    for _ in range(200):
        rng.shuffle(order)
        k_st = rng.randint(2, n_stores - 2)
        tgt = set(order[:k_st])
        R = sum(deg[i] for i in tgt)
        if 0.35 * n <= R <= 0.65 * n:
            break
    else:
        return None
    region_of = [regions[0] if i in tgt else None for i in range(n_stores)]
    others = [i for i in range(n_stores) if i not in tgt]
    for j, i in enumerate(others):  # every other region used at least once
        region_of[i] = regions[1 + j % (n_regions - 1)]
    in_ids = [ids[i] for i in range(n_stores) if i in tgt for _ in range(deg[i])]
    out_ids = [ids[i] for i in range(n_stores) if i not in tgt for _ in range(deg[i])]
    k = t - answer  # joined rows moved to other regions; the gold answer becomes `answer`
    if len(in_ids) < t - k or len(out_ids) < k:
        return None
    stores = {"columns": ["store_id", "name", "region"],
              "rows": [[ids[i], names[i], region_of[i]] for i in range(n_stores)]}
    city, cat, reg = low["filters"]["customers"][1], low["filters"]["products"][1], regions[0]
    f1, f2, f3 = f"customers.city = '{city}'", f"products.category = '{cat}'", f"stores.region = '{reg}'"
    q = lambda w: f"SELECT COUNT(*) {FROM4} WHERE {w}"
    sql = q(f"{f1} AND {f2} AND {f3}")
    shortcuts = {"drop_city": q(f"{f2} AND {f3}"), "drop_second_filter": q(f"{f1} AND {f3}"),
                 "drop_region": q(f"{f1} AND {f2}")}
    out = []
    for inst, J in ((low, jl), (high, jh)):
        J = J[:]
        rng.shuffle(J)
        j_out, j_in = set(J[:k]), set(J[k:])
        a, b = in_ids[:], out_ids[:]
        rng.shuffle(a)
        rng.shuffle(b)
        col = [None] * n
        for i in j_in:
            col[i] = a.pop()
        for i in j_out:
            col[i] = b.pop()
        pool = a + b
        rng.shuffle(pool)
        col = [v if v is not None else pool.pop() for v in col]
        o = inst["tables"]["orders"]
        qi = o["columns"].index("qty")
        o["columns"] = o["columns"][:qi] + ["store_id"] + o["columns"][qi:]
        o["rows"] = [r[:qi] + [s] + r[qi:] for r, s in zip(o["rows"], col)]
        inst["tables"]["stores"] = copy.deepcopy(stores)
        order4 = ["customers", "orders", "products", "stores"]
        inst.update({
            "instance_id": f"{prefix}{inst['instance_id']}", "pair_id": f"{prefix}{inst['pair_id']}",
            "schema": "star4", "k": 4, "template": "count_rows", "query": "count",
            "table_order": order4, "surface_plan": order4,
            "joins": inst["joins"] + [["orders", "store_id", "stores", "store_id"]],
            "filters": {**inst["filters"], "stores": ["region", reg]},
            "sql": sql, "shortcut_sql": shortcuts,
            "question": (f"How many orders were placed by customers whose city is {city} for products "
                         f"whose category is {cat} at stores whose region is {reg}?"),
        })
        for key in ("D_C", "D_P", "t_join", "near_miss_total"):
            inst.pop(key, None)
        out.append(_finish(inst))
    return out


def make_ext_pair(rng, kind, pair_id, p, answer, min_ratio, base_ratio):
    base_answer = answer if kind == "sum" else answer + rng.randint(1, 3)
    pair = make_balance_pair(rng, pair_id, "A-balanced", p, base_answer, base_ratio)
    if pair is None or pair[0]["template"] != "count_rows":
        return None
    prefix = "SUM-" if kind == "sum" else "STAR-"
    out = to_sum(pair, rng, prefix) if kind == "sum" else to_star(pair, rng, prefix, answer)
    if out is None:
        return None
    low, high = out
    if low["answer"] != high["answer"] or (kind == "star4" and low["answer"] != answer):
        return None
    if high["M_min"] < min_ratio * low["M_min"]:
        return None
    if any(v == x["answer"] for x in out for v in x["shortcuts"].values()):
        return None
    try:
        check_twins(low, high)
    except AssertionError:
        return None
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kind", choices=KINDS, required=True)
    ap.add_argument("--pairs", type=int, default=150)
    ap.add_argument("--seed", type=int, default=40)
    ap.add_argument("--min-ratio", type=float, default=3.0, help="required M_min(high)/M_min(low) after the transform")
    ap.add_argument("--base-ratio", type=float, default=5.0, help="--min-ratio of the A-balanced base pair")
    ap.add_argument("--max-answer", type=int, default=4, help="star4: answers 1..N (sum answers follow from qty)")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = Path(args.out or f"data/ext/{args.kind}.jsonl")
    rng = random.Random(args.seed)
    p = Params()
    insts, draws = [], 0
    for n in range(args.pairs):
        answer = 1 + n % args.max_answer
        for _ in range(20000):
            draws += 1
            pair = make_ext_pair(rng, args.kind, f"{n:04d}", p, answer, args.min_ratio, args.base_ratio)
            if pair:
                insts += pair
                break
        else:
            raise SystemExit(f"no valid {args.kind} pair for answer {answer}; lower --min-ratio")
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for inst in insts:
            fh.write(json.dumps(inst) + "\n")
    lo = [i for i in insts if i["twin"] == "low"]
    hi = [i for i in insts if i["twin"] == "high"]
    ratio = [h["M_min"] / l["M_min"] for l, h in zip(lo, hi)]
    print(f"wrote {len(insts)} instances ({args.pairs} pairs, {draws} draws) -> {out}")
    print(f"  M_min low median={statistics.median(i['M_min'] for i in lo)} high median="
          f"{statistics.median(i['M_min'] for i in hi)} ratio median={statistics.median(ratio):.1f} min={min(ratio):.1f}")
    print(f"  M_surface ratio median={statistics.median(h['M_surface'] / l['M_surface'] for l, h in zip(lo, hi)):.2f}"
          f"  tokens median={statistics.median(i['n_tokens'] for i in insts)}"
          f"  answers={dict(sorted(Counter(i['answer'] for i in lo).items()))}"
          f"  small_side={dict(Counter(i['small_side'] for i in lo))}")


if __name__ == "__main__":
    main()

"""Near-miss-controlled pairs: separate "intermediate state" from "rows that match one filter".

In the chain customers - orders - products with filters city = X and category = Y let
  D_C = orders of the target customers      (rows matching only the customer filter)
  D_P = orders of the target products       (rows matching only the product filter)
  t   = rows matching both (the join size)
  near-miss rows = (D_C - t) + (D_P - t)
  M_min     = min(max(q, D_C, t), max(f, D_P, t))   (cheapest plan starts from the smaller side)
  M_surface = max(q, D_C, t)                        (plan that follows the prompt: customers first)
The main pilot raised D_C and D_P together, so a bigger M_min always came with more near-miss
rows. These two families hold the TOTAL D_C + D_P fixed inside every pair and move only how
it is split:

  A-balanced  low twin: lopsided split (one side tiny, the other large)   -> M_min small
              high twin: even split                                       -> M_min large
              near-miss total identical. If near-miss density drove failure there would be no gap.
              `small_side` says which side is tiny in the low twin (the prompt asks about
              customers first, so small_side = products means the prompt-order plan is bad).
  B-swap      low twin (D_C, D_P) = (m, B), high twin = (B, m)
              M_min and near-miss total identical; only the prompt-order plan differs
              (M_surface m vs B). A gap here means models follow the prompt's order.

Both twins still share every column's multiset of values, the question and the gold answer.

    python -m ijoin.generate_balance --family A-balanced --pairs 200 --seed 10 --out data/balance/a_balanced.jsonl
    python -m ijoin.generate_balance --family B-swap     --pairs 200 --seed 11 --out data/balance/b_swap.jsonl
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
from collections import Counter, defaultdict
from dataclasses import asdict
from dataclasses import replace
from itertools import combinations
from math import comb
from pathlib import Path

from .generate import (QUESTIONS, Params, check_twins, degree_sequence, nonce_words,
                       pair_second_column, spread, sql_for, swap_into)
from .groundtruth import analyze
from .prompts import build_prompt, count_tokens

FAMILIES = ("A-balanced", "B-swap")

# A second domain with the same chain structure. Pairs are built in the shop domain, then every
# table, column, identifier prefix and the question are renamed; ground truth is recomputed.
DOMAINS = {
    "school": {
        "tables": {"customers": "students", "orders": "enrollments", "products": "courses"},
        "columns": {"cust_id": "student_id", "city": "major", "order_id": "enroll_id",
                    "prod_id": "course_id", "qty": "credits", "category": "department"},
        "product_name": "title",
        "id_prefix": {"C": "S", "O": "E", "P": "K"},
        "questions": {
            "count_rows": "How many enrollments were made by students whose major is {city} "
                          "in courses whose department is {cat}?",
            "count_distinct": "How many distinct students whose major is {city} are enrolled in "
                              "at least one course whose department is {cat}?",
        },
    },
}


def rename_domain(inst: dict, domain: str, pair_prefix: str) -> dict:
    """Same instance in another domain; everything that depends on names is recomputed."""
    d = DOMAINS[domain]
    tmap, cmap = d["tables"], d["columns"]
    id_cols = {"cust_id", "order_id", "prod_id"}

    def col(table, c):
        return d["product_name"] if (table, c) == ("products", "name") else cmap.get(c, c)

    def rid(v):
        return d["id_prefix"][v[0]] + v[1:]

    tables = {}
    for name, t in inst["tables"].items():
        idx = [j for j, c in enumerate(t["columns"]) if c in id_cols]
        rows = [[rid(v) if j in idx else v for j, v in enumerate(r)] for r in t["rows"]]
        tables[tmap[name]] = {"columns": [col(name, c) for c in t["columns"]], "rows": rows}
    city, cat = inst["filters"]["customers"][1], inst["filters"]["products"][1]
    sel = "COUNT(*)" if inst["template"] == "count_rows" else "COUNT(DISTINCT students.student_id)"
    frm = ("FROM students JOIN enrollments ON enrollments.student_id = students.student_id "
           "JOIN courses ON enrollments.course_id = courses.course_id")
    f1, f2 = f"students.major = '{city}'", f"courses.department = '{cat}'"
    q = lambda s, w: f"SELECT {s} {frm} WHERE {w}"
    shortcuts = {"drop_city": q(sel, f2), "drop_second_filter": q(sel, f1)}
    if inst["template"] == "count_distinct":
        shortcuts["rows_not_distinct"] = q("COUNT(*)", f"{f1} AND {f2}")
        shortcuts["all_city_customers"] = f"SELECT COUNT(*) FROM students WHERE {f1}"

    out = {k: v for k, v in inst.items() if k in
           ("twin", "pair_type", "schema", "k", "template", "small_side", "D_C", "D_P", "t_join", "near_miss_total")}
    out.update({
        "instance_id": inst["instance_id"].replace(inst["pair_id"], pair_prefix + inst["pair_id"]),
        "pair_id": pair_prefix + inst["pair_id"], "domain": domain, "tables": tables,
        "table_order": [tmap[t] for t in inst["table_order"]], "surface_plan": [tmap[t] for t in inst["surface_plan"]],
        "joins": [[tmap[a], col(a, ca), tmap[b], col(b, cb)] for a, ca, b, cb in inst["joins"]],
        "filters": {"students": ["major", city], "courses": ["department", cat]},
        "question": d["questions"][inst["template"]].format(city=city, cat=cat),
        "sql": q(sel, f"{f1} AND {f2}"), "shortcut_sql": shortcuts,
    })
    out.update(analyze(out))
    for key in ("answer", "M_min", "M_surface"):
        assert out[key] == inst[key], f"{key} changed under renaming"
    prompt = build_prompt(out, "direct")
    out["n_chars"], out["n_tokens"] = len(prompt), count_tokens(prompt)
    return out


def sums_index(deg: list[int], size: int, rng: random.Random | None = None, cap: int = 200_000) -> dict[int, list[tuple]]:
    """degree sum -> size-subsets of entities with that sum: all of them when there are at
    most `cap` (always true at scale 1), else `cap` random ones (larger tables)."""
    idx = defaultdict(list)
    if rng is None or comb(len(deg), size) <= cap:
        subsets = combinations(range(len(deg)), size)
    else:
        subsets = {tuple(sorted(rng.sample(range(len(deg)), size))) for _ in range(cap)}
    for c in subsets:
        idx[sum(deg[i] for i in c)].append(c)
    return idx


def min_peak(p: Params, a: int, b: int, t: int) -> int:
    return min(max(p.q, a, t), max(p.f, b, t))


def search_a_balanced(rng, ci, pi, p, t, small_side, ratio):
    small_idx, big_idx = (ci, pi) if small_side == "customers" else (pi, ci)
    m_choices = [m for m in small_idx if max(t + p.low_slack[0], p.q) <= m <= t + p.low_slack[1] + 2]
    if not m_choices:
        return None
    m = rng.choice(m_choices)
    big_choices = [B for B in big_idx if B >= (2 * ratio - 1) * m and m + B - t <= p.n_orders]
    if not big_choices:
        return None
    B = rng.choice(big_choices)
    total = m + B
    best = None  # most even split of `total` that both degree distributions can realise
    for a2 in ci:
        b2 = total - a2
        if b2 in pi and a2 >= t and b2 >= t:
            gap = abs(a2 - b2)
            if best is None or gap < best[0] or (gap == best[0] and rng.random() < 0.5):
                best = (gap, a2, b2)
    if best is None:
        return None
    _, a2, b2 = best
    a1, b1 = (m, B) if small_side == "customers" else (B, m)
    if min_peak(p, a2, b2, t) < ratio * min_peak(p, a1, b1, t):
        return None
    return (rng.choice(ci[a1]), rng.choice(pi[b1])), (rng.choice(ci[a2]), rng.choice(pi[b2]))


def search_b_swap(rng, ci, pi, p, t, ratio):
    shared = sorted(set(ci) & set(pi))
    m_choices = [m for m in shared if max(t + p.low_slack[0], p.q) <= m <= t + p.low_slack[1] + 2]
    if not m_choices:
        return None
    m = rng.choice(m_choices)
    big = [B for B in shared if B >= ratio * m and m + B - t <= p.n_orders]
    if not big:
        return None
    B = rng.choice(big)
    return (rng.choice(ci[m]), rng.choice(pi[B])), (rng.choice(ci[B]), rng.choice(pi[m]))


def make_balance_pair(rng: random.Random, pair_id: str, family: str, p: Params, answer: int, ratio: float):
    """Return [low, high] instances with the same gold answer and near-miss total, or None."""
    used: set = set()
    template = rng.choice(["count_rows", "count_distinct"])
    if template == "count_rows":
        t, t_c = answer, rng.randint(1, min(answer, p.q))
    else:
        t_c = answer
        if t_c > p.q - 1:
            return None
        t = rng.randint(t_c + 1, max(t_c + 1, p.t_max))

    deg_c = degree_sequence(rng, p.n_customers, p.n_orders, p.alpha)
    deg_p = degree_sequence(rng, p.n_products, p.n_orders, p.alpha)
    ci, pi = sums_index(deg_c, p.q, rng), sums_index(deg_p, p.f, rng)
    small_side = rng.choice(["customers", "products"]) if family == "A-balanced" else "customers"
    found = (search_a_balanced(rng, ci, pi, p, t, small_side, ratio) if family == "A-balanced"
             else search_b_swap(rng, ci, pi, p, t, ratio))
    if found is None:
        return None
    (c_low, p_low), (c_high, p_high) = found

    cities = nonce_words(rng, p.n_cities, used)
    cats = nonce_words(rng, p.n_categories, used)
    w_c, w_p, w_o = (max(w, len(str(n))) for w, n in ((2, p.n_customers), (2, p.n_products), (3, p.n_orders)))
    cust_ids = [f"C{i + 1:0{w_c}d}" for i in range(p.n_customers)]
    cust_names = nonce_words(rng, p.n_customers, used)
    prod_ids = [f"P{i + 1:0{w_p}d}" for i in range(p.n_products)]
    prod_names = nonce_words(rng, p.n_products, used)
    cid_col = [cust_ids[i] for i, d in enumerate(deg_c) for _ in range(d)]
    rng.shuffle(cid_col)
    qty_col = [rng.randint(1, 9) for _ in range(p.n_orders)]
    order_ids = [f"O{i + 1:0{w_o}d}" for i in range(p.n_orders)]

    def labels(n, target, others_pool, target_set):
        out = [None] * n
        for i in target_set:
            out[i] = target
        rest = spread(rng, others_pool, n - len(target_set))
        return [v if v is not None else rest.pop() for v in out]

    city_low = labels(p.n_customers, cities[0], cities[1:], c_low)
    cat_low = labels(p.n_products, cats[0], cats[1:], p_low)
    city_high = swap_into(city_low, c_low, c_high, cities[0], rng)
    cat_high = swap_into(cat_low, p_low, p_high, cats[0], rng)

    twins = {}
    for twin, cset, pset, city, cat in (("low", c_low, p_low, city_low, cat_low),
                                         ("high", c_high, p_high, city_high, cat_high)):
        tgt = [prod_ids[i] for i in pset for _ in range(deg_p[i])]
        oth = [prod_ids[i] for i in range(p.n_products) if i not in pset for _ in range(deg_p[i])]
        pid_col = pair_second_column(rng, cid_col, {cust_ids[i] for i in cset}, tgt, oth, t, t_c)
        if pid_col is None:
            return None
        twins[twin] = {
            "customers": {"columns": ["cust_id", "name", "city"],
                          "rows": [list(r) for r in zip(cust_ids, cust_names, city)]},
            "orders": {"columns": ["order_id", "cust_id", "prod_id", "qty"],
                       "rows": [list(r) for r in zip(order_ids, cid_col, pid_col, qty_col)]},
            "products": {"columns": ["prod_id", "name", "category"],
                         "rows": [list(r) for r in zip(prod_ids, prod_names, cat)]},
        }

    table_order = ["customers", "orders", "products"]
    sql, shortcut_sql = sql_for("chain3", template, cities[0], cats[0])
    expected = t if template == "count_rows" else t_c
    out = []
    for twin in ("low", "high"):
        inst = {
            "instance_id": f"{pair_id}-{twin}", "pair_id": pair_id, "twin": twin,
            "pair_type": family, "schema": "chain3", "k": 3, "template": template,
            "tables": twins[twin], "table_order": table_order, "surface_plan": table_order,
            "joins": [["orders", "cust_id", "customers", "cust_id"], ["orders", "prod_id", "products", "prod_id"]],
            "filters": {"customers": ["city", cities[0]], "products": ["category", cats[0]]},
            "question": QUESTIONS[("chain3", template)].format(city=cities[0], cat=cats[0]),
            "sql": sql, "shortcut_sql": shortcut_sql, "small_side": small_side,
        }
        inst.update(analyze(inst))
        sz = inst["subset_sizes"]
        d_c, d_p, joined = sz["customers+orders"], sz["orders+products"], sz["customers+orders+products"]
        inst.update({"D_C": d_c, "D_P": d_p, "t_join": joined, "near_miss_total": (d_c - joined) + (d_p - joined)})
        prompt = build_prompt(inst, "direct")
        inst["n_chars"], inst["n_tokens"] = len(prompt), count_tokens(prompt)
        out.append(inst)

    low, high = out
    if not (low["answer"] == high["answer"] == expected):
        return None
    if low["near_miss_total"] != high["near_miss_total"]:
        return None
    if family == "A-balanced":
        if high["M_min"] < ratio * low["M_min"]:
            return None
    else:
        if low["M_min"] != high["M_min"] or high["M_surface"] < ratio * low["M_surface"]:
            return None
    for inst in out:
        if any(v == inst["answer"] for v in inst["shortcuts"].values()):
            return None
    check_twins(low, high)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--family", choices=FAMILIES, required=True)
    ap.add_argument("--pairs", type=int, default=200)
    ap.add_argument("--seed", type=int, default=10)
    ap.add_argument("--min-ratio", type=float, default=5.0,
                    help="A-balanced: M_min(high)/M_min(low); B-swap: M_surface(high)/M_surface(low)")
    ap.add_argument("--max-ratio", type=float, default=0.0,
                    help="reject pairs whose ratio exceeds this (0 = no limit); with --min-ratio gives a ratio band")
    ap.add_argument("--max-answer", type=int, default=4)
    ap.add_argument("--scale", type=int, default=1,
                    help="multiply customers, products and orders (harder tables; 1 = the pilot size)")
    ap.add_argument("--domain", choices=["shop", *DOMAINS], default="shop",
                    help="shop = customers/orders/products; school = students/enrollments/courses")
    ap.add_argument("--id-prefix", default="", help="prepended to pair ids (keeps ids unique across sets)")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    out = Path(args.out or f"data/balance/{args.family.lower().replace('-', '_')}.jsonl")

    p = Params()
    if args.scale != 1:
        p = replace(p, n_customers=p.n_customers * args.scale, n_products=p.n_products * args.scale,
                    n_orders=p.n_orders * args.scale)
    rng = random.Random(args.seed)
    prefix = args.id_prefix + ("AB" if args.family == "A-balanced" else "BS") + (f"x{args.scale}-" if args.scale != 1 else "")
    answers = list(range(1, args.max_answer + 1))
    insts, attempts = [], 0
    for n in range(args.pairs):
        answer = answers[n % len(answers)]
        for _ in range(20000):
            attempts += 1
            pair = make_balance_pair(rng, f"{prefix}{n:04d}", args.family, p, answer, args.min_ratio)
            if pair and args.max_ratio:
                key = "M_min" if args.family == "A-balanced" else "M_surface"
                if pair[1][key] / pair[0][key] > args.max_ratio:
                    pair = None
            if pair:
                if args.domain != "shop":
                    pair = [rename_domain(x, args.domain, f"{args.domain[:3]}-") for x in pair]
                    check_twins(*pair)
                insts += pair
                break
        else:
            raise SystemExit(f"no valid pair for answer {answer}; lower --min-ratio")

    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for inst in insts:
            fh.write(json.dumps(inst) + "\n")
    out.with_suffix(".params.json").write_text(
        json.dumps({"family": args.family, "seed": args.seed, "pairs": args.pairs,
                    "min_ratio": args.min_ratio, "max_ratio": args.max_ratio, "scale": args.scale, "domain": args.domain, **asdict(p)}, indent=2))

    lo = [i for i in insts if i["twin"] == "low"]
    hi = [i for i in insts if i["twin"] == "high"]
    metric = "M_min" if args.family == "A-balanced" else "M_surface"
    ratio = [h[metric] / l[metric] for l, h in zip(lo, hi)]
    print(f"wrote {len(insts)} instances ({args.pairs} pairs, {attempts} draws) -> {out}")
    print(f"  {args.family}: {metric} low median={statistics.median(i[metric] for i in lo)} "
          f"high median={statistics.median(i[metric] for i in hi)} ratio median={statistics.median(ratio):.1f} min={min(ratio):.1f}")
    print(f"  near-miss total identical in all pairs: {all(l['near_miss_total'] == h['near_miss_total'] for l, h in zip(lo, hi))}"
          f"  (median {statistics.median(i['near_miss_total'] for i in lo)})")
    print(f"  M_min equal in all pairs: {all(l['M_min'] == h['M_min'] for l, h in zip(lo, hi))}"
          f"  | median (D_C, D_P) low=({statistics.median(i['D_C'] for i in lo)}, {statistics.median(i['D_P'] for i in lo)})"
          f" high=({statistics.median(i['D_C'] for i in hi)}, {statistics.median(i['D_P'] for i in hi)})")
    print(f"  tokens median={statistics.median(i['n_tokens'] for i in insts)} max diff in a pair="
          f"{max(abs(h['n_tokens'] - l['n_tokens']) for l, h in zip(lo, hi))}"
          f"  small_side={dict(Counter(i['small_side'] for i in lo))}  answers={dict(sorted(Counter(i['answer'] for i in lo).items()))}")


if __name__ == "__main__":
    main()

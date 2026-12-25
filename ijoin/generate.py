"""Type A minimal-pair generator (Phase 0 pilot).

Each pair is two instances ("low" and "high" twin) that share:
  * the schema, every row count, the query (NL and SQL) and the gold answer;
  * the multiset of values in every column (so character counts are identical and
    token counts differ by at most a few tokens);
  * the first foreign-key column of `orders` (cust_id) row for row.
They differ only in (a) which customers carry the target city, (b) which products
carry the target category / which orders carry the target status, and (c) how the
second column (prod_id or status) is paired with the order rows. In the low twin the
filtered entities have few orders; in the high twin they have many, so every plan's
partial join results are larger (M_min grows by a controlled factor).

Usage:
    python -m ijoin.generate --pairs 200 --out data/pilot/instances.jsonl
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path

from .groundtruth import analyze
from .prompts import build_prompt, count_tokens

ONSETS = ["b", "d", "f", "g", "k", "l", "m", "n", "p", "r", "s", "t", "v", "z",
          "br", "dr", "gr", "kl", "pr", "st", "tr", "sk", "fl", "vr", "sh", "th"]
VOWELS = ["a", "e", "i", "o", "u", "ai", "ou", "ei", "oa"]
CODAS = ["", "", "", "n", "r", "l", "s", "x", "nd", "rt"]


@dataclass
class Params:
    n_customers: int = 20
    n_products: int = 15
    n_orders: int = 120
    q: int = 4                 # customers carrying the target city
    f: int = 3                 # products carrying the target category
    n_cities: int = 5
    n_categories: int = 4
    n_statuses: int = 4
    status_frac: float = 0.4   # chain2: share of orders with the target status (fixed in both twins)
    alpha: float = 1.5         # skew of the order-count (fan-out) distribution
    t_min: int = 2             # gold join size range
    t_max: int = 5
    low_slack: tuple = (2, 5)  # low twin: filtered side has t+2 .. t+5 orders
    min_ratio: float = 8.0     # required M_min(high) / M_min(low)


def nonce_words(rng: random.Random, n: int, used: set) -> list[str]:
    out = []
    while len(out) < n:
        w = "".join(rng.choice(ONSETS) + rng.choice(VOWELS) for _ in range(rng.randint(2, 3)))
        w = (w + rng.choice(CODAS)).capitalize()
        if w not in used and 5 <= len(w) <= 11:
            used.add(w)
            out.append(w)
    return out


def degree_sequence(rng: random.Random, n: int, total: int, alpha: float) -> list[int]:
    """Heavy-tailed number of orders per entity, each entity >= 1, summing to total."""
    w = [1 / (r + 1) ** alpha for r in range(n)]
    rng.shuffle(w)
    deg = [1] * n
    for i in rng.choices(range(n), weights=w, k=total - n):
        deg[i] += 1
    return deg


def pick_low_high(rng, deg, size, low_lo, low_hi):
    """Pick a low-degree set (total degree in [low_lo, low_hi]) and a high-degree set."""
    order = sorted(range(len(deg)), key=lambda i: (deg[i], rng.random()))
    for _ in range(300):
        low = rng.sample(order[: size + 5], size)
        if low_lo <= sum(deg[i] for i in low) <= low_hi:
            break
    else:
        return None
    high = rng.sample(order[-(size + 2):], size)
    return sorted(low), sorted(high)


def swap_into(values: list, base_set, new_set, target, rng) -> list:
    """Copy of `values` where `target` moves from base_set positions to new_set positions
    by swapping cells, so the column multiset and all other cells are unchanged."""
    out = list(values)
    gain = sorted(set(new_set) - set(base_set))
    lose = sorted(set(base_set) - set(new_set))
    rng.shuffle(lose)
    for g, l in zip(gain, lose):
        out[g], out[l] = out[l], out[g]
    assert {i for i, v in enumerate(out) if v == target} == set(new_set)
    return out


def pair_second_column(rng, first_col, key_set, target_tokens, other_tokens, t, t_c):
    """Build the second column of `orders` so that exactly t rows whose first value is in
    key_set get a target token, spread over exactly t_c distinct keys. Every other
    target token goes to a row outside key_set. Returns None if infeasible."""
    rows_by_key = defaultdict(list)
    for i, v in enumerate(first_col):
        if v in key_set:
            rows_by_key[v].append(i)
    keys = sorted(rows_by_key)
    if len(keys) < t_c:
        return None
    for _ in range(100):
        chosen = rng.sample(keys, t_c)
        pool = [i for k in chosen for i in rows_by_key[k]]
        if len(pool) >= t:
            break
    else:
        return None
    hit = [rng.choice(rows_by_key[k]) for k in chosen]
    hit += rng.sample([i for i in pool if i not in hit], t - t_c)
    key_rows = {i for k in keys for i in rows_by_key[k]}
    outside = [i for i in range(len(first_col)) if i not in key_rows]
    n_out = len(target_tokens) - t
    if n_out < 0 or n_out > len(outside):
        return None
    tgt, oth = list(target_tokens), list(other_tokens)
    rng.shuffle(tgt)
    rng.shuffle(oth)
    col = [None] * len(first_col)
    for i in hit + rng.sample(outside, n_out):
        col[i] = tgt.pop()
    for i in range(len(col)):
        if col[i] is None:
            col[i] = oth.pop()
    assert not tgt and not oth
    return col


def spread(rng, values: list[str], n: int) -> list[str]:
    """n draws covering every value at least once (n >= len(values))."""
    out = list(values) + [rng.choice(values) for _ in range(n - len(values))]
    rng.shuffle(out)
    return out


QUESTIONS = {
    ("chain3", "count_rows"): "How many orders were placed by customers whose city is {city} for products whose category is {cat}?",
    ("chain3", "count_distinct"): "How many distinct customers whose city is {city} placed at least one order for a product whose category is {cat}?",
    ("chain2", "count_rows"): "How many orders with status {status} were placed by customers whose city is {city}?",
    ("chain2", "count_distinct"): "How many distinct customers whose city is {city} have at least one order with status {status}?",
}


# chain3 is the Type A pair: M_min (filters pushed down) differs between twins.
# chain2 is a pushdown control: with both filters pushed down a 2-table join's only
# intermediate is the answer itself, so M_min is equal by construction; the twins
# differ only in M_late (join first, filter later). A gap there means the model does
# not filter early.
RATIO_METRIC = {"chain3": "M_min", "chain2": "M_late_min"}
PAIR_TYPE = {"chain3": "A", "chain2": "A-pushdown-control"}


def sql_for(schema, template, city, other):
    sel = "COUNT(*)" if template == "count_rows" else "COUNT(DISTINCT customers.cust_id)"
    if schema == "chain3":
        frm = ("FROM customers JOIN orders ON orders.cust_id = customers.cust_id "
               "JOIN products ON orders.prod_id = products.prod_id")
        f1, f2 = f"customers.city = '{city}'", f"products.category = '{other}'"
    else:
        frm = "FROM customers JOIN orders ON orders.cust_id = customers.cust_id"
        f1, f2 = f"customers.city = '{city}'", f"orders.status = '{other}'"
    q = lambda s, w: f"SELECT {s} {frm} WHERE {w}"
    shortcuts = {"drop_city": q(sel, f2), "drop_second_filter": q(sel, f1)}
    if template == "count_distinct":
        shortcuts["rows_not_distinct"] = q("COUNT(*)", f"{f1} AND {f2}")
        shortcuts["all_city_customers"] = f"SELECT COUNT(*) FROM customers WHERE {f1}"
    return q(sel, f"{f1} AND {f2}"), shortcuts


def quick_ratio(schema, p, t, deg_c, low_c, high_c, deg_p=None, low_p=None, high_p=None, n_target=None):
    """Closed-form M ratio used to reject draws before running DuckDB (which re-checks)."""
    dc = lambda s: sum(deg_c[i] for i in s)
    if schema == "chain3":
        dp = lambda s: sum(deg_p[i] for i in s)
        m = lambda cs, ps: min(max(p.q, dc(cs), t), max(p.f, dp(ps), t))
        return m(high_c, high_p) / m(low_c, low_p)
    m = lambda cs: min(max(p.q, dc(cs)), n_target)  # M_late of chain2
    return m(high_c) / m(low_c)


def make_pair(rng: random.Random, pair_id: str, schema: str, p: Params, answer: int):
    """Return [low, high] instances whose gold answer is `answer`, or None if this draw
    fails a constraint."""
    used: set = set()
    template = rng.choice(["count_rows", "count_distinct"])
    if template == "count_rows":
        t, t_c = answer, rng.randint(1, min(answer, p.q))
    else:  # distinct customers < joined rows, so counting rows is a detectable error
        t_c = answer
        if t_c > p.q - 1:
            return None
        t = rng.randint(t_c + 1, max(t_c + 1, p.t_max))

    cities = nonce_words(rng, p.n_cities, used)
    cust_ids = [f"C{i + 1:02d}" for i in range(p.n_customers)]
    cust_names = nonce_words(rng, p.n_customers, used)
    deg_c = degree_sequence(rng, p.n_customers, p.n_orders, p.alpha)
    picked = pick_low_high(rng, deg_c, p.q, t + p.low_slack[0], t + p.low_slack[1])
    if not picked:
        return None
    low_c, high_c = picked

    # cid column is identical in both twins
    cid_col = [cust_ids[i] for i, d in enumerate(deg_c) for _ in range(d)]
    rng.shuffle(cid_col)
    qty_col = [rng.randint(1, 9) for _ in range(p.n_orders)]
    order_ids = [f"O{i + 1:03d}" for i in range(p.n_orders)]

    city_low = [None] * p.n_customers
    for i in low_c:
        city_low[i] = cities[0]
    others = spread(rng, cities[1:], p.n_customers - p.q)
    for i in range(p.n_customers):
        if city_low[i] is None:
            city_low[i] = others.pop()
    city_high = swap_into(city_low, low_c, high_c, cities[0], rng)

    twins = {}
    if schema == "chain3":
        cats = nonce_words(rng, p.n_categories, used)
        prod_ids = [f"P{i + 1:02d}" for i in range(p.n_products)]
        prod_names = nonce_words(rng, p.n_products, used)
        deg_p = degree_sequence(rng, p.n_products, p.n_orders, p.alpha)
        picked = pick_low_high(rng, deg_p, p.f, t + p.low_slack[0], t + p.low_slack[1])
        if not picked:
            return None
        low_p, high_p = picked
        if quick_ratio(schema, p, t, deg_c, low_c, high_c, deg_p, low_p, high_p) < p.min_ratio:
            return None
        cat_low = [None] * p.n_products
        for i in low_p:
            cat_low[i] = cats[0]
        others = spread(rng, cats[1:], p.n_products - p.f)
        for i in range(p.n_products):
            if cat_low[i] is None:
                cat_low[i] = others.pop()
        cat_high = swap_into(cat_low, low_p, high_p, cats[0], rng)
        second_target, second_value = cats[0], cats[0]

        for twin, city, cat, cset, pset in (("low", city_low, cat_low, low_c, low_p),
                                             ("high", city_high, cat_high, high_c, high_p)):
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
        joins = [["orders", "cust_id", "customers", "cust_id"], ["orders", "prod_id", "products", "prod_id"]]
        filters = {"customers": ["city", cities[0]], "products": ["category", second_value]}
        question = QUESTIONS[(schema, template)].format(city=cities[0], cat=second_value)
    else:  # chain2: customers -- orders, second filter on orders.status
        statuses = nonce_words(rng, p.n_statuses, used)
        n_target = round(p.status_frac * p.n_orders)
        if quick_ratio(schema, p, t, deg_c, low_c, high_c, n_target=n_target) < p.min_ratio:
            return None
        tgt = [statuses[0]] * n_target
        oth = spread(rng, statuses[1:], p.n_orders - n_target)
        for twin, city, cset in (("low", city_low, low_c), ("high", city_high, high_c)):
            status_col = pair_second_column(rng, cid_col, {cust_ids[i] for i in cset}, tgt, oth, t, t_c)
            if status_col is None:
                return None
            twins[twin] = {
                "customers": {"columns": ["cust_id", "name", "city"],
                              "rows": [list(r) for r in zip(cust_ids, cust_names, city)]},
                "orders": {"columns": ["order_id", "cust_id", "status", "qty"],
                           "rows": [list(r) for r in zip(order_ids, cid_col, status_col, qty_col)]},
            }
        table_order = ["customers", "orders"]
        joins = [["orders", "cust_id", "customers", "cust_id"]]
        second_value = statuses[0]
        filters = {"customers": ["city", cities[0]], "orders": ["status", second_value]}
        question = QUESTIONS[(schema, template)].format(city=cities[0], status=second_value)

    sql, shortcut_sql = sql_for(schema, template, cities[0], second_value)
    expected = t if template == "count_rows" else t_c
    out = []
    for twin in ("low", "high"):
        inst = {
            "instance_id": f"{pair_id}-{twin}", "pair_id": pair_id, "twin": twin,
            "pair_type": PAIR_TYPE[schema], "schema": schema, "k": len(table_order), "template": template,
            "tables": twins[twin], "table_order": table_order, "surface_plan": table_order,
            "joins": joins, "filters": filters, "question": question,
            "sql": sql, "shortcut_sql": shortcut_sql,
        }
        inst.update(analyze(inst))
        prompt = build_prompt(inst, "direct")
        inst["n_chars"] = len(prompt)
        inst["n_tokens"] = count_tokens(prompt)
        out.append(inst)

    low, high = out
    if not (low["answer"] == high["answer"] == expected):
        return None
    if high[RATIO_METRIC[schema]] < p.min_ratio * low[RATIO_METRIC[schema]]:
        return None
    for inst in out:  # a single-filter / wrong-aggregate shortcut must never hit the gold answer
        if any(v == inst["answer"] for v in inst["shortcuts"].values()):
            return None
    check_twins(low, high)
    return out


def check_twins(a: dict, b: dict) -> None:
    """Invariants of a minimal pair; raises AssertionError if violated."""
    assert a["question"] == b["question"] and a["sql"] == b["sql"] and a["answer"] == b["answer"]
    assert a["n_chars"] == b["n_chars"], "character counts differ"
    assert abs(a["n_tokens"] - b["n_tokens"]) <= max(3, 0.01 * a["n_tokens"]), "token counts differ"
    for name, ta in a["tables"].items():
        tb = b["tables"][name]
        assert ta["columns"] == tb["columns"] and len(ta["rows"]) == len(tb["rows"])
        for j in range(len(ta["columns"])):
            assert Counter(r[j] for r in ta["rows"]) == Counter(r[j] for r in tb["rows"]), f"{name} col {j} multiset differs"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pairs", type=int, default=200)
    ap.add_argument("--schemas", default="chain3",
                    help="comma list, pairs split evenly: chain3 (Type A) and/or chain2 (pushdown control)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--max-answer", type=int, default=4, help="gold answers cycle over 1..max-answer")
    ap.add_argument("--out", default="data/pilot/instances.jsonl")
    for field, val in asdict(Params()).items():
        if not isinstance(val, tuple):
            ap.add_argument(f"--{field.replace('_', '-')}", type=type(val), default=val)
    args = ap.parse_args()
    p = Params(**{k: getattr(args, k) for k in asdict(Params()) if hasattr(args, k)})

    rng = random.Random(args.seed)
    schemas = args.schemas.split(",")
    insts, attempts = [], 0
    answers = list(range(1, args.max_answer + 1))
    for n in range(args.pairs):
        schema = schemas[n % len(schemas)]
        answer = answers[(n // len(schemas)) % len(answers)]  # gold answers stratified uniformly
        for _ in range(20000):
            attempts += 1
            pair = make_pair(rng, f"A{n:04d}", schema, p, answer)
            if pair:
                insts += pair
                break
        else:
            raise SystemExit(f"{schema}, answer {answer}: no valid pair; relax --min-ratio or lower --max-answer")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for inst in insts:
            fh.write(json.dumps(inst) + "\n")
    (out.parent / "generator_params.json").write_text(
        json.dumps({"seed": args.seed, "pairs": args.pairs, "schemas": schemas, **asdict(p)}, indent=2))

    print(f"wrote {len(insts)} instances ({args.pairs} pairs, {attempts} draws) -> {out}")
    for schema in schemas:
        sub = [i for i in insts if i["schema"] == schema]
        lo = [i for i in sub if i["twin"] == "low"]
        hi = [i for i in sub if i["twin"] == "high"]
        m = RATIO_METRIC[schema]
        ratio = [h[m] / l[m] for l, h in zip(lo, hi)]
        tokdiff = [abs(h["n_tokens"] - l["n_tokens"]) for l, h in zip(lo, hi)]
        print(f"  {schema}: pairs={len(lo)}  {m} low median={statistics.median(i[m] for i in lo)}"
              f"  high median={statistics.median(i[m] for i in hi)}"
              f"  ratio median={statistics.median(ratio):.1f} min={min(ratio):.1f}"
              f"  tokens median={statistics.median(i['n_tokens'] for i in sub)}"
              f"  max token diff={max(tokdiff)}"
              f"  answers={dict(sorted(Counter(i['answer'] for i in lo).items()))}")


if __name__ == "__main__":
    main()

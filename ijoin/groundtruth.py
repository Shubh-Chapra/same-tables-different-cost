"""Ground truth via DuckDB: gold answer, shortcut answers, and intermediate cardinalities
for every left-deep plan (filters pushed to scans, no cross products)."""
from __future__ import annotations

import itertools

import duckdb
import pandas as pd


def frames(inst: dict) -> dict[str, pd.DataFrame]:
    return {name: pd.DataFrame(t["rows"], columns=t["columns"]) for name, t in inst["tables"].items()}


def _connected(subset: set[str], joins: list) -> bool:
    subset = set(subset)
    start = next(iter(subset))
    seen, stack = {start}, [start]
    while stack:
        a = stack.pop()
        for x, _, y, _ in joins:
            for u, v in ((x, y), (y, x)):
                if u == a and v in subset and v not in seen:
                    seen.add(v)
                    stack.append(v)
    return seen == subset


def _subset_sql(inst: dict, subset, filtered=None) -> str:
    """COUNT(*) of the join of `subset`, applying filters only for tables in `filtered`
    (default: all of them, i.e. filters pushed down to the scans)."""
    filtered = subset if filtered is None else filtered
    tables = [t for t in inst["table_order"] if t in subset]
    preds = [f"{a}.{ca} = {b}.{cb}" for a, ca, b, cb in inst["joins"] if a in subset and b in subset]
    preds += [f"{t}.{col} = '{val}'" for t, (col, val) in inst["filters"].items() if t in subset and t in filtered]
    return f"SELECT COUNT(*) FROM {', '.join(tables)} WHERE {' AND '.join(preds) or 'TRUE'}"


def plan_key(tables) -> str:
    return "+".join(sorted(tables))


def analyze(inst: dict) -> dict:
    """Return answer, shortcut answers, per-subset sizes and per-plan cardinality profiles."""
    con = duckdb.connect()
    for name, df in frames(inst).items():
        con.register(name, df)

    answer = con.execute(inst["sql"]).fetchone()[0]
    shortcuts = {name: con.execute(sql).fetchone()[0] for name, sql in inst["shortcut_sql"].items()}

    tables = inst["table_order"]
    sizes = {}
    for r in range(1, len(tables) + 1):
        for subset in itertools.combinations(tables, r):
            if _connected(set(subset), inst["joins"]):
                sizes[plan_key(subset)] = con.execute(_subset_sql(inst, subset)).fetchone()[0]

    plans = []
    for order in itertools.permutations(tables):
        prefixes = [order[: j + 1] for j in range(len(order))]
        if not all(_connected(set(p), inst["joins"]) for p in prefixes):
            continue
        cards = [sizes[plan_key(p)] for p in prefixes]
        # "late filter" variant: only the driving table is filtered at scan; every other
        # filter is applied once all joins are done (join-then-filter execution).
        late = [con.execute(_subset_sql(inst, p, filtered={order[0]})).fetchone()[0] for p in prefixes]
        late.append(cards[-1])
        plans.append({"order": list(order), "cards": cards, "M": max(cards), "S": sum(cards),
                      "cards_late": late, "M_late": max(late)})
    con.close()

    surface = next(p for p in plans if p["order"] == inst["surface_plan"])
    return {
        "M_late_min": min(p["M_late"] for p in plans),
        "M_late_surface": surface["M_late"],
        "answer": int(answer),
        "shortcuts": {k: int(v) for k, v in shortcuts.items()},
        "subset_sizes": sizes,
        "plans": plans,
        "M_min": min(p["M"] for p in plans),
        "M_max": max(p["M"] for p in plans),
        "M_surface": surface["M"],
        "S_min": min(p["S"] for p in plans),
        "S_surface": surface["S"],
    }

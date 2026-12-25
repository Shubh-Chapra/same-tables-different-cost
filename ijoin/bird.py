"""Real-data check on BIRD (dev): do intermediate join sizes predict errors beyond input size?

From BIRD dev we keep questions whose gold SQL is a plain COUNT over an inner join of 2-4
distinct tables (no subqueries, grouping, ordering, OR at the top level, or self-joins). For
each we build a *context database* small enough to paste into a prompt:

  - rows of the gold join that satisfy the WHERE clause (answer rows),
  - rows of the join without the WHERE clause (rows that join but fail a filter),
  - random rows of each table (rows that do not join),
  - only the columns the gold SQL uses, plus each table's primary key.

The gold answer is the gold SQL executed on exactly the tables shown (SQLite), so the instance is
self-contained. Intermediate sizes are computed on the same tables, as in the synthetic sets: for
every order of the tables whose prefixes are connected, the size of each prefix join with every
predicate pushed down as far as its tables allow; M = the largest prefix, M_min = the best order,
M_surface = the FROM order. Context sizes are randomised so that M varies across questions; the
analysis (ijoin.bird_analyze) asks whether M_min predicts errors after tokens, rows, number of
tables and answer size are controlled.

    python -m ijoin.bird build --bird data/bird_raw/dev_20240627 --out data/bird/bird.jsonl
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
import re
import sqlite3
import statistics
from collections import Counter
from pathlib import Path

from .prompts import build_prompt, count_tokens

BAD = re.compile(r"\b(GROUP\s+BY|ORDER\s+BY|LIMIT|HAVING|UNION|INTERSECT|EXCEPT|CASE|IIF|CAST|LEFT|RIGHT|"
                 r"OUTER|CROSS|NATURAL|USING|EXISTS|WITH)\b", re.I)
TOKEN = re.compile(r"""'(?:[^']|'')*'|"(?:[^"])*"|`[^`]*`|\[[^\]]*\]|\w+|<=|>=|<>|!=|\S""")


def tokens(s: str) -> list[str]:
    return TOKEN.findall(s)


def unq(name: str) -> str:
    return name[1:-1] if name[:1] in "`\"[" else name


def split_top(text: str, word: str) -> list[str] | None:
    """Split on a top-level keyword (AND / OR), respecting parentheses and BETWEEN x AND y."""
    toks, parts, cur, depth, between = tokens(text), [], [], 0, 0
    for t in toks:
        u = t.upper()
        if t == "(":
            depth += 1
        elif t == ")":
            depth -= 1
        if depth == 0 and u == "BETWEEN":
            between += 1
        if depth == 0 and u == word:
            if word == "AND" and between:
                between -= 1
            else:
                parts.append(cur)
                cur = []
                continue
        cur.append(t)
    parts.append(cur)
    return [" ".join(p) for p in parts]


def refs(text: str) -> list[tuple[str, str]]:
    """(alias, column) pairs written as alias.column."""
    t = tokens(text)
    return [(unq(t[i - 1]), unq(t[i + 1])) for i in range(1, len(t) - 1) if t[i] == "."]


def parse(sql: str) -> dict | None:
    sql = sql.strip().rstrip(";").strip()
    if BAD.search(sql) or len(re.findall(r"\bSELECT\b", sql, re.I)) != 1:
        return None
    m = re.match(r"^SELECT\s+(?P<sel>.+?)\s+FROM\s+(?P<frm>.+?)(?:\s+WHERE\s+(?P<where>.+))?$", sql, re.I | re.S)
    if not m:
        return None
    sel, frm, where = m["sel"], m["frm"], m["where"] or ""
    if not re.fullmatch(r"COUNT\s*\(\s*(DISTINCT\s+)?[^()]+\)", sel.strip(), re.I):
        return None
    # FROM: t [AS] a (INNER JOIN|JOIN) t [AS] a ON cond ...
    parts = re.split(r"\s+(?:INNER\s+)?JOIN\s+", frm.strip(), flags=re.I)
    if not 2 <= len(parts) <= 4:
        return None
    aliases, conds = {}, []
    for k, part in enumerate(parts):
        on = re.split(r"\s+ON\s+", part, maxsplit=1, flags=re.I)
        if (k == 0) != (len(on) == 1):
            return None
        tt = tokens(on[0])
        if len(tt) == 1:
            tname, alias = unq(tt[0]), unq(tt[0])
        elif len(tt) == 2:
            tname, alias = unq(tt[0]), unq(tt[1])
        elif len(tt) == 3 and tt[1].upper() == "AS":
            tname, alias = unq(tt[0]), unq(tt[2])
        else:
            return None
        if alias in aliases or tname in aliases.values():
            return None  # self-join or duplicate alias
        aliases[alias] = tname
        if k:
            conds += split_top(on[1], "AND")
    if len(split_top(where, "OR")) > 1 if where else False:
        return None
    wh = split_top(where, "AND") if where else []
    joins, preds = [], []
    for c in conds + wh:
        r = refs(c)
        if not r or any(a not in aliases for a, _ in r):
            return None  # unqualified or unknown reference
        al = sorted({a for a, _ in r})
        t = tokens(c)
        if len(al) == 2 and len(t) == 7 and t[3] == "=":
            joins.append((unq(t[0]), unq(t[2]), unq(t[4]), unq(t[6])))
        else:
            preds.append((c, al))
    sel_refs = refs(sel)
    if any(a not in aliases for a, _ in sel_refs):
        return None
    cols = {a: [] for a in aliases}
    for a, c in refs(sel) + [x for c in conds + wh for x in refs(c)]:
        if c not in cols[a]:
            cols[a].append(c)
    if not joins or not _connected(set(aliases), joins):
        return None
    return {"aliases": aliases, "order": list(aliases), "joins": joins, "preds": preds, "cols": cols,
            "from_sql": frm, "where_sql": where, "sel": sel}


def _connected(subset: set, joins) -> bool:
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


def q(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def plan_sizes(con, p) -> dict:
    """Prefix-join sizes for every connected left-deep order, predicates pushed down."""
    al = p["order"]
    memo = {}

    def size(subset):
        key = frozenset(subset)
        if key not in memo:
            frm = ", ".join(f"{q(p['aliases'][a])} AS {q(a)}" for a in subset)
            cond = [f"{q(a)}.{q(ca)} = {q(b)}.{q(cb)}" for a, ca, b, cb in p["joins"] if a in key and b in key]
            cond += [f"({c})" for c, a in p["preds"] if set(a) <= key]
            memo[key] = con.execute(f"SELECT COUNT(*) FROM {frm} WHERE {' AND '.join(cond) or '1'}").fetchone()[0]
        return memo[key]

    plans = []
    for order in itertools.permutations(al):
        prefixes = [order[: j + 1] for j in range(len(order))]
        if not all(_connected(set(x), p["joins"]) for x in prefixes):
            continue
        cards = [size(x) for x in prefixes]
        plans.append({"order": [p["aliases"][a] for a in order], "cards": cards, "M": max(cards)})
    surface = next(x for x in plans if x["order"] == [p["aliases"][a] for a in al]) if any(
        x["order"] == [p["aliases"][a] for a in al] for x in plans) else None
    filtered = {p["aliases"][a]: size((a,)) for a in al}
    return {"plans": plans, "M_min": min(x["M"] for x in plans), "M_max": max(x["M"] for x in plans),
            "M_surface": surface["M"] if surface else None, "filtered_rows": filtered,
            "join_out": size(tuple(al))}


def near_miss(con, p) -> int:
    """Rows of the join (all join conditions, no filters dropped wholesale) that fail exactly one predicate:
    the analogue of the synthetic sets' near-miss rows (an order passing one filter but not the other)."""
    al = p["order"]
    frm = ", ".join(f"{q(p['aliases'][a])} AS {q(a)}" for a in al)
    joins = [f"{q(a)}.{q(ca)} = {q(b)}.{q(cb)}" for a, ca, b, cb in p["joins"]]
    preds = [c for c, _ in p["preds"]]
    total = 0
    for i, c in enumerate(preds):
        cond = joins + [f"({x})" for j, x in enumerate(preds) if j != i] + [f"NOT ({c})"]
        total += con.execute(f"SELECT COUNT(*) FROM {frm} WHERE {' AND '.join(cond)}").fetchone()[0]
    return total


def pk_cols(con, table) -> list[str]:
    info = con.execute(f"PRAGMA table_info({q(table)})").fetchall()
    return [r[1] for r in sorted(info, key=lambda r: r[5]) if r[5] > 0]


def build_context(src, p, rng, n_pos, n_bg, n_dis, max_rows, n_side=None):
    """Tables (shown columns only) assembled from answer rows, joining rows and random rows."""
    al = p["order"]
    show = {}
    for a in al:
        t = p["aliases"][a]
        names = {r[1].lower(): r[1] for r in src.execute(f"PRAGMA table_info({q(t)})").fetchall()}
        cols = []
        for c in pk_cols(src, t) + p["cols"][a]:  # canonical spelling, no case-insensitive duplicates
            c = names.get(c.lower(), c)
            if c.lower() not in {x.lower() for x in cols}:
                cols.append(c)
        show[a] = cols
    sel = ", ".join(f"{q(a)}.{q(c)}" for a in al for c in show[a])
    rows = {a: [] for a in al}

    def add(result):
        for r in result:
            k = 0
            for a in al:
                n = len(show[a])
                rows[a].append(tuple(r[k:k + n]))
                k += n

    # deterministic pseudo-random order (SQLite's random() cannot be seeded)
    seed = rng.randint(1, 10**6)
    mult = [rng.randint(10**5, 10**6) for _ in al]
    key = " + ".join(f"{q(a)}.rowid * {m}" for a, m in zip(al, mult))
    order = f"ORDER BY (({key}) * 2654435761 + {seed}) % 2147483647"
    if p["where_sql"]:
        add(src.execute(f"SELECT {sel} FROM {p['from_sql']} WHERE {p['where_sql']} {order} LIMIT {n_pos}").fetchall())
    add(src.execute(f"SELECT {sel} FROM {p['from_sql']} {order} LIMIT {n_bg}").fetchall())
    for a in al:  # rows that pass this table's own filters (they enlarge intermediate results)
        own = [c for c, x in p["preds"] if x == [a]]
        if own and n_side and n_side.get(a):
            cols = ", ".join(f"{q(a)}.{q(c)}" for c in show[a])
            o1 = f"ORDER BY (({q(a)}.rowid * {mult[0]}) * 2654435761 + {seed}) % 2147483647"
            rows[a] += [tuple(r) for r in src.execute(
                f"SELECT {cols} FROM {q(p['aliases'][a])} AS {q(a)} WHERE {' AND '.join(own)} {o1} LIMIT {n_side[a]}").fetchall()]
    for a in al:
        cols = ", ".join(q(c) for c in show[a])
        o1 = f"ORDER BY ((rowid * {mult[0]}) * 2654435761 + {seed}) % 2147483647"
        rows[a] += [tuple(r) for r in src.execute(f"SELECT {cols} FROM {q(p['aliases'][a])} {o1} LIMIT {n_dis}").fetchall()]
    tables = {}
    for a in al:
        types = {r[1]: r[2] for r in src.execute(f"PRAGMA table_info({q(p['aliases'][a])})").fetchall()}
        uniq = list(dict.fromkeys(rows[a]))  # keep first occurrence, drop duplicates
        if len(uniq) > max_rows:
            return None
        rng.shuffle(uniq)
        tables[p["aliases"][a]] = {"columns": show[a], "types": [types.get(c, "") for c in show[a]],
                                   "rows": [list(r) for r in uniq]}
    return tables


def fmt(v):
    if v is None:
        return "NULL"
    if isinstance(v, float) and v.is_integer():
        return str(int(v)) if abs(v) < 1e15 else str(v)
    return str(v)


def context_db(tables) -> sqlite3.Connection:
    con = sqlite3.connect(":memory:")
    for name, t in tables.items():
        cols = ", ".join(f"{q(c)} {ty}" for c, ty in zip(t["columns"], t.get("types") or [""] * len(t["columns"])))
        con.execute(f"CREATE TABLE {q(name)} ({cols})")
        con.executemany(f"INSERT INTO {q(name)} VALUES ({', '.join('?' * len(t['columns']))})", t["rows"])
    return con


def build(args):
    root = Path(args.bird)
    dev = json.loads((root / "dev.json").read_text(encoding="utf-8"))
    rng = random.Random(args.seed)
    kept, reasons, out = 0, Counter(), []
    for ex in dev:
        p = parse(ex["SQL"])
        if p is None:
            reasons["sql shape"] += 1
            continue
        src = sqlite3.connect(f"file:{root / 'dev_databases' / ex['db_id'] / (ex['db_id'] + '.sqlite')}?mode=ro", uri=True)
        src.execute("PRAGMA query_only = 1")
        made = []
        for attempt in range(6 * args.per_question):
            if len(made) == args.per_question:
                break
            n_bg = rng.randint(args.min_bg, args.max_bg)
            n_side = {a: rng.randint(0, args.max_side) for a in p["order"]}
            try:
                tables = build_context(src, p, rng, rng.randint(1, args.max_pos), n_bg,
                                       rng.randint(2, args.max_dis), args.max_rows, n_side)
            except sqlite3.Error as e:
                reasons[f"sqlite: {str(e)[:40]}"] += 1
                break
            if tables is None:
                reasons["too many rows"] += 1
                continue
            con = context_db(tables)  # typed values: comparisons behave as in the source DB
            try:
                ans = con.execute(ex["SQL"].strip().rstrip(";")).fetchone()[0]
                sizes = plan_sizes(con, p)
            except sqlite3.Error as e:
                reasons[f"context sqlite: {str(e)[:40]}"] += 1
                break
            if not isinstance(ans, int) or ans > args.max_answer:
                reasons["answer"] += 1
                continue
            for t in tables.values():  # what the model sees
                t["rows"] = [[fmt(v) for v in r] for r in t["rows"]]
            inst = {
                "instance_id": f"BIRD{ex['question_id']}-{len(made)}", "pair_id": f"BIRD{ex['question_id']}", "twin": "single",
                "pair_type": "bird", "schema": ex["db_id"], "k": len(p["order"]), "template": "count",
                "difficulty": ex.get("difficulty"), "tables": tables,
                "table_order": [p["aliases"][a] for a in p["order"]],
                "question": ex["question"] + (f" (Hint: {ex['evidence']})" if ex.get("evidence") else ""),
                "sql": ex["SQL"], "answer": int(ans), "n_rows": sum(len(t["rows"]) for t in tables.values()),
                "n_preds": len(p["preds"]), **sizes,
            }
            prompt = build_prompt(inst, "cot")
            inst["n_chars"], inst["n_tokens"] = len(prompt), count_tokens(prompt)
            if inst["n_tokens"] > args.max_tokens:
                reasons["too many tokens"] += 1
                continue
            made.append(inst)
        src.close()
        if made:
            out += made
            kept += 1
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        for inst in out:
            fh.write(json.dumps(inst) + "\n")
    print(f"kept {kept} of {len(dev)} BIRD dev questions, {len(out)} instances -> {args.out}")
    print("  dropped:", dict(reasons.most_common()))
    if out:
        med = lambda k: statistics.median(i[k] for i in out)
        print(f"  tables={dict(Counter(i['k'] for i in out))} dbs={dict(Counter(i['schema'] for i in out))}")
        print(f"  median tokens={med('n_tokens')} rows={med('n_rows')} M_min={med('M_min')} answer={med('answer')} "
              f"zero answers={sum(i['answer'] == 0 for i in out)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--bird", default="data/bird_raw/dev_20240627")
    b.add_argument("--out", default="data/bird/bird.jsonl")
    b.add_argument("--seed", type=int, default=0)
    b.add_argument("--max-pos", type=int, default=8)
    b.add_argument("--min-bg", type=int, default=5)
    b.add_argument("--max-bg", type=int, default=60)
    b.add_argument("--max-dis", type=int, default=25)
    b.add_argument("--max-rows", type=int, default=150, help="per table")
    b.add_argument("--max-side", type=int, default=50, help="rows passing one table's own filters, per table")
    b.add_argument("--per-question", type=int, default=2, help="context databases per question")
    b.add_argument("--max-tokens", type=int, default=12000)
    b.add_argument("--max-answer", type=int, default=200)
    args = ap.parse_args()
    if args.cmd == "build":
        build(args)


if __name__ == "__main__":
    main()

"""Invariant checks for generated minimal pairs, recomputed with pandas (independent of
DuckDB). Run: python -m pytest -q"""
import json
import random
from collections import Counter
from pathlib import Path

import pandas as pd
import pytest

from ijoin.generate import Params, check_twins, make_pair
from ijoin.groundtruth import frames
from ijoin.prompts import parse_answer


def pandas_answer(inst):
    f = frames(inst)
    j = f["orders"].merge(f["customers"], on="cust_id")
    if inst["schema"] == "chain3":
        j = j.merge(f["products"], on="prod_id")
    for col, val in inst["filters"].values():
        j = j[j[col] == val]
    return len(j) if inst["template"] == "count_rows" else j["cust_id"].nunique()


@pytest.fixture(scope="module")
def pairs():
    rng = random.Random(123)
    out = []
    for schema in ("chain3", "chain2"):
        for answer in (1, 2, 3, 4):
            while True:
                pair = make_pair(rng, f"T{len(out)}", schema, Params(), answer)
                if pair:
                    out.append(pair)
                    break
    return out


def test_answers_match_pandas_and_twin(pairs):
    for low, high in pairs:
        assert pandas_answer(low) == low["answer"] == pandas_answer(high) == high["answer"]


def test_twins_identical_surface(pairs):
    for low, high in pairs:
        check_twins(low, high)
        assert low["n_tokens"] == high["n_tokens"]
        # first FK column and order ids identical row for row
        assert [r[:2] for r in low["tables"]["orders"]["rows"]] == [r[:2] for r in high["tables"]["orders"]["rows"]]


def test_m_ratio(pairs):
    for low, high in pairs:
        key = "M_min" if low["schema"] == "chain3" else "M_late_min"
        assert high[key] >= Params().min_ratio * low[key]
        if low["schema"] == "chain2":  # pushdown control: pushed-down M is equal by design
            assert low["M_min"] == high["M_min"]


def test_shortcuts_never_hit(pairs):
    for pair in pairs:
        for inst in pair:
            assert inst["answer"] not in inst["shortcuts"].values()


def test_pilot_file_if_present():
    path = Path("data/pilot/instances.jsonl")
    if not path.exists():
        pytest.skip("pilot data not generated")
    rows = [json.loads(l) for l in path.open(encoding="utf-8")]
    by_pair = {}
    for r in rows:
        by_pair.setdefault(r["pair_id"], {})[r["twin"]] = r
    for p in by_pair.values():
        assert pandas_answer(p["low"]) == p["low"]["answer"] == p["high"]["answer"]
        check_twins(p["low"], p["high"])
    assert len(set(Counter(p["low"]["answer"] for p in by_pair.values()).values())) == 1  # stratified


@pytest.mark.parametrize("text,mode,want", [
    ("Final answer: 3", "direct", 3),
    ("**Final answer:** 12", "cot", 12),
    ("so 2 rows... Final Answer: $\\boxed{4}$", "cot", 4),
    ("7", "direct", 7),
    ("there are 3 then 4", "cot", None),
    ("Final answer: 2\nwait, Final answer: 5", "cot", 5),
    (None, "cot", None),
])
def test_parse_answer(text, mode, want):
    assert parse_answer(text, mode) == want

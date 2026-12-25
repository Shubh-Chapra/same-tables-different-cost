"""Generality sets (ijoin.generate_ext): SUM queries and the 4-table star."""
import random
from collections import Counter

import pandas as pd
import pytest

from ijoin.generate import Params, check_twins
from ijoin.generate_ext import make_ext_pair


def _pairs(kind, n, seed):
    rng, out = random.Random(seed), []
    for i in range(n):
        for _ in range(20000):
            pair = make_ext_pair(rng, kind, f"{i:04d}", Params(), 1 + i % 4, 3.0, 5.0)
            if pair:
                out.append(pair)
                break
    assert len(out) == n
    return out


@pytest.fixture(scope="module")
def sum_pairs():
    return _pairs("sum", 4, 7)


@pytest.fixture(scope="module")
def star_pairs():
    return _pairs("star4", 4, 8)


def _df(inst, name):
    t = inst["tables"][name]
    return pd.DataFrame(t["rows"], columns=t["columns"])


def _joined(inst):
    o = _df(inst, "orders").merge(_df(inst, "customers"), on="cust_id").merge(
        _df(inst, "products"), on="prod_id", suffixes=("_c", "_p"))
    o = o[(o["city"] == inst["filters"]["customers"][1]) & (o["category"] == inst["filters"]["products"][1])]
    if "stores" in inst["tables"]:
        o = o.merge(_df(inst, "stores"), on="store_id")
    return o


def test_sum_answer_by_independent_count(sum_pairs):
    for low, high in sum_pairs:
        for inst in (low, high):
            assert int(_joined(inst)["qty"].sum()) == inst["answer"]
        assert low["answer"] == high["answer"]
        check_twins(low, high)


def test_star_answer_by_independent_count(star_pairs):
    for low, high in star_pairs:
        for inst in (low, high):
            j = _joined(inst)
            assert int((j["region"] == inst["filters"]["stores"][1]).sum()) == inst["answer"]
            assert len(j) > inst["answer"], "region filter must matter"
        assert low["tables"]["stores"] == high["tables"]["stores"]
        check_twins(low, high)


@pytest.mark.parametrize("kind", ["sum", "star4"])
def test_manipulation_and_guards(kind, sum_pairs, star_pairs):
    for low, high in (sum_pairs if kind == "sum" else star_pairs):
        assert high["M_min"] >= 3.0 * low["M_min"]
        for inst in (low, high):
            assert all(v != inst["answer"] for v in inst["shortcuts"].values())
        for name in low["tables"]:
            for j in range(len(low["tables"][name]["columns"])):
                assert Counter(r[j] for r in low["tables"][name]["rows"]) == \
                    Counter(r[j] for r in high["tables"][name]["rows"])

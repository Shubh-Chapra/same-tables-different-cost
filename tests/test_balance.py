"""Invariants of the near-miss-controlled pair families and the no-tables control.
Gold answers are recomputed with pandas, independent of DuckDB. Run: python -m pytest -q"""
import random
from dataclasses import replace

import pandas as pd
import pytest

from ijoin.generate import Params, check_twins
from ijoin.generate_balance import make_balance_pair
from ijoin.groundtruth import frames
from ijoin.prompts import build_prompt


def pandas_answer(inst):
    f = frames(inst)
    j = f["orders"].merge(f["customers"], on="cust_id").merge(f["products"], on="prod_id")
    for col, val in inst["filters"].values():
        j = j[j[col] == val]
    return len(j) if inst["template"] == "count_rows" else j["cust_id"].nunique()


def near_miss(inst):
    f = frames(inst)
    (cc, cv), (pc, pv) = inst["filters"]["customers"], inst["filters"]["products"]
    cust = set(f["customers"][f["customers"][cc] == cv]["cust_id"])
    prod = set(f["products"][f["products"][pc] == pv]["prod_id"])
    o = f["orders"]
    by_c, by_p = o["cust_id"].isin(cust), o["prod_id"].isin(prod)
    return int((by_c ^ by_p).sum()), int(by_c.sum()), int(by_p.sum())


@pytest.fixture(scope="module", params=[("A-balanced", 1), ("B-swap", 1), ("A-balanced", 3), ("B-swap", 3)],
                ids=lambda v: f"{v[0]}-x{v[1]}")
def pairs(request):
    family, scale = request.param
    rng, out = random.Random(7), []
    p = replace(Params(), n_customers=20 * scale, n_products=15 * scale, n_orders=120 * scale)
    for answer in (1, 2, 3, 4):
        for _ in range(3):
            while True:
                pair = make_balance_pair(rng, f"T{len(out)}", family, p, answer, 5.0)
                if pair:
                    out.append(pair)
                    break
    return family, out


def test_gold_and_surface_invariants(pairs):
    _, ps = pairs
    for low, high in ps:
        assert pandas_answer(low) == low["answer"] == pandas_answer(high) == high["answer"]
        check_twins(low, high)


def test_near_miss_total_identical_by_independent_count(pairs):
    _, ps = pairs
    for low, high in ps:
        assert near_miss(low)[0] == near_miss(high)[0] == low["near_miss_total"] == high["near_miss_total"]


def test_family_specific_manipulation(pairs):
    family, ps = pairs
    for low, high in ps:
        if family == "A-balanced":
            assert high["M_min"] >= 5.0 * low["M_min"]
            d_lo, d_hi = sorted((low["D_C"], low["D_P"])), sorted((high["D_C"], high["D_P"]))
            assert d_lo[0] < d_hi[0]          # the low twin is the more lopsided one
        else:
            assert low["M_min"] == high["M_min"]
            assert high["M_surface"] >= 5.0 * low["M_surface"]
            assert (low["D_C"], low["D_P"]) == (high["D_P"], high["D_C"])   # sides swapped


def test_no_shortcut_hits_gold(pairs):
    _, ps = pairs
    for pair in ps:
        for inst in pair:
            assert inst["answer"] not in inst["shortcuts"].values()


def test_no_tables_variant_hides_data_and_is_identical_across_twins(pairs):
    _, ps = pairs
    low, high = ps[0]
    for mode in ("direct", "cot"):
        a, b = build_prompt(low, mode, "no-tables"), build_prompt(high, mode, "no-tables")
        assert a == b
        assert "|" not in a and low["question"] in a
        assert low["tables"]["customers"]["rows"][0][2] not in a      # no table cell leaks in
    assert "|" in build_prompt(low, "direct")                         # the full prompt still has the tables


@pytest.fixture(scope="module", params=["A-balanced", "B-swap"])
def school_pairs(request):
    from ijoin.generate_balance import rename_domain
    rng, out = random.Random(11), []
    for answer in (1, 2, 3, 4):
        while True:
            pair = make_balance_pair(rng, f"T{len(out)}", request.param, Params(), answer, 5.0)
            if pair:
                out.append((pair, [rename_domain(x, "school", "sch-") for x in pair]))
                break
    return out


def test_school_domain_keeps_answer_and_near_miss_by_independent_count(school_pairs):
    for (shop_low, shop_high), (low, high) in school_pairs:
        check_twins(low, high)
        for shop, sch in ((shop_low, low), (shop_high, high)):
            f = frames(sch)
            j = f["enrollments"].merge(f["students"], on="student_id").merge(f["courses"], on="course_id")
            for col, val in sch["filters"].values():
                j = j[j[col] == val]
            gold = len(j) if sch["template"] == "count_rows" else j["student_id"].nunique()
            assert gold == sch["answer"] == shop["answer"]
            st = set(f["students"][f["students"]["major"] == sch["filters"]["students"][1]]["student_id"])
            co = set(f["courses"][f["courses"]["department"] == sch["filters"]["courses"][1]]["course_id"])
            e = f["enrollments"]
            assert int((e["student_id"].isin(st) ^ e["course_id"].isin(co)).sum()) == shop["near_miss_total"]
            assert "customer" not in build_prompt(sch, "direct").lower()  # no shop vocabulary leaks

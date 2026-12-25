import math
import random

import numpy as np
import pandas as pd

from ijoin.materialize import contrast, make_versions, passing
from ijoin.prompts import build_prompt
from ijoin.repeat import clogit
from ijoin.run import load_jsonl

SRC = "data/balance/balance_all.jsonl"
MAT = "data/materialize/materialize.jsonl"
REP = "data/repeat/abal_x5.jsonl"


def test_materialized_versions_keep_answer_and_size():
    for inst in load_jsonl(SRC)[:60]:
        push, rand = make_versions(inst)
        assert push["answer"] == rand["answer"] == inst["answer"]
        assert push["n_orders"] == rand["n_orders"] == inst["M_min"]
        assert push["tables"]["customers"] == inst["tables"]["customers"]
        assert push["tables"]["products"] == inst["tables"]["products"]
        side = push["pushdown_side"]
        key = "cust_id" if side == "customers" else "prod_id"
        o = push["tables"]["orders"]
        ok = passing(inst, side)
        assert all(r[o["columns"].index(key)] in ok for r in o["rows"])
        # the random control contains every row of the join result
        pc, pp = passing(inst, "customers"), passing(inst, "products")
        oc = inst["tables"]["orders"]["columns"]
        join = [r for r in inst["tables"]["orders"]["rows"] if r[oc.index("cust_id")] in pc and r[oc.index("prod_id")] in pp]
        assert all(r in rand["tables"]["orders"]["rows"] for r in join)
        assert "Plan:" not in build_prompt(push, "cot")


def test_built_files():
    m = load_jsonl(MAT)
    assert len(m) == 1200 and len({r["instance_id"] for r in m}) == 1200
    r = load_jsonl(REP)
    assert len(r) == 1500 and len({x["instance_id"] for x in r}) == 1500
    assert {x["pair_type"] for x in r} == {"A-balanced"}
    by = {}
    for x in r:
        by.setdefault(x["orig_instance_id"], set()).add(build_prompt(x, "cot"))
    assert all(len(v) == 1 for v in by.values())  # five identical prompts per instance


def _mock_mat(effect: bool, seed=0):
    rng = random.Random(seed)
    rows = []
    for i in range(300):
        for cond in ("full", "pushdown", "random"):
            p = 0.5 + (0.25 if (effect and cond == "pushdown") else 0)
            rows.append({"orig_instance_id": f"I{i}", "pair_id": f"P{i // 2}", "cell": "m", "condition": cond,
                         "y": int(rng.random() < p)})
    return pd.DataFrame(rows)


def test_materialize_contrast_detects_only_real_effect():
    assert contrast(_mock_mat(True), "pushdown", "full", n_boot=200)["ci_lo"] > 1
    r = contrast(_mock_mat(False), "pushdown", "full", n_boot=200)
    assert r["ci_lo"] < 1 < r["ci_hi"]


def _mock_rep(sensitive: bool, seed=0):
    rng = random.Random(seed)
    rows = []
    for i, inst in enumerate(load_jsonl(SRC)):
        if inst["pair_type"] != "A-balanced":
            continue
        for k in range(1, 6):
            p = 0.95 - 0.12 * math.log2(inst["M_min"]) if sensitive else 0.6
            rows.append({"pair_id": inst["pair_id"], "cell": "m", "sample": k, "twin": inst["twin"],
                         "l_mmin": np.log2(inst["M_min"]), "y": int(rng.random() < max(p, 0.05))})
    return pd.DataFrame(rows)


def test_repeat_clogit_detects_only_real_effect():
    assert clogit(_mock_rep(True), n_boot=200)["or_ci_hi"] < 1
    r = clogit(_mock_rep(False), n_boot=200)
    assert r["or_ci_lo"] < 1 < r["or_ci_hi"]

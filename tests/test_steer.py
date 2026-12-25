import json
import math
import random

from ijoin.prompts import build_prompt, count_tokens
from ijoin.run import load_jsonl
from ijoin.steer import HINT, analyze, first_side, make_steered

SRC = "data/balance/balance_all.jsonl"


def _some(n=40):
    return load_jsonl(SRC)[:n]


def test_prompt_without_hint_unchanged():
    inst = _some(1)[0]
    p = build_prompt(inst, "cot")
    assert "Plan:" not in p
    assert p.endswith("Final answer: <integer>")


def test_steered_versions_differ_only_in_the_hint():
    for inst in _some():
        a, b = make_steered(inst)
        assert {a["steer"], b["steer"]} == {"customers", "products"}
        for s in (a, b):
            assert s["tables"] == inst["tables"] and s["answer"] == inst["answer"]
            assert s["question"] == inst["question"]
            m = [p["M"] for p in inst["plans"] if p["order"][0] == s["steer"] and p["order"][1] == "orders"]
            assert s["M_steered"] == m[0]
            x, y = inst["filters"]["customers"][1], inst["filters"]["products"][1]
            assert x in s["hint"] and y in s["hint"]
            assert s["hint"] in build_prompt(s, "cot")
        assert abs(count_tokens(build_prompt(a, "cot")) - count_tokens(build_prompt(b, "cot"))) <= 2
        assert min(a["M_steered"], b["M_steered"]) == inst["M_min"]


def test_first_side():
    assert first_side("Customers in X: C04, C11. Products: P03") == "customers"
    assert first_side("Products P03, P09; then customers C04") == "products"
    assert first_side("no ids here") is None


def _mock(tmp_path, sensitive: bool):
    insts = [s for inst in load_jsonl(SRC) for s in make_steered(inst)]
    path = tmp_path / "steer.jsonl"
    path.write_text("\n".join(json.dumps(s) for s in insts), encoding="utf-8")
    rng = random.Random(0)
    resp = []
    for s in insts:
        p = 0.95 - 0.12 * math.log2(s["M_steered"]) if sensitive else 0.6
        side_ids = "C01 P01" if s["steer"] == "customers" else "P01 C01"
        resp.append({"model": "mock/x", "mode": "cot", "instance_id": s["instance_id"], "pair_id": s["pair_id"],
                     "correct": rng.random() < max(p, 0.05), "timestamp": 0, "content": side_ids,
                     "completion_tokens": 100})
    rdir = tmp_path / "resp"
    rdir.mkdir()
    (rdir / "mock.jsonl").write_text("\n".join(json.dumps(r) for r in resp), encoding="utf-8")

    class A:
        instances, responses, outdir, boot = str(path), str(rdir / "*.jsonl"), str(tmp_path / "out"), 200
    analyze(A)
    import pandas as pd
    t = pd.read_csv(tmp_path / "out" / "steer_clogit.csv")
    return t[(t["scope"] == "all cells") & (t["subset"] == "all responses")].iloc[0]


def test_analysis_detects_effect_only_when_present(tmp_path):
    sens = _mock(tmp_path / "s", True) if (tmp_path / "s").mkdir() is None else None
    flat = _mock(tmp_path / "f", False) if (tmp_path / "f").mkdir() is None else None
    assert sens["ci_hi"] < 1
    assert flat["ci_lo"] < 1 < flat["ci_hi"]

"""Probing set-up: row positions in the probing prompt and row labels (no model needed)."""
import json

from ijoin.probe import probe_prompt, row_end_chars, row_labels


def _insts():
    out = []
    for path in ("data/pilot/instances.jsonl", "data/balance/a_balanced.jsonl"):
        with open(path, encoding="utf-8") as fh:
            out += [json.loads(next(fh)) for _ in range(6)]
    return out


def test_row_positions_point_at_each_orders_row():
    for inst in _insts():
        text = "<|im_start|>user\n" + probe_prompt(inst) + "<|im_end|>\n<|im_start|>assistant\n"
        ends = row_end_chars(text, inst)
        rows = inst["tables"]["orders"]["rows"]
        assert len(ends) == len(rows)
        for e, r in zip(ends, rows):
            assert text[e] == "|" and text[:e].rsplit("\n", 1)[1].startswith(f"| {r[0]} |")


def test_question_precedes_all_tables():
    for inst in _insts():
        text = probe_prompt(inst)
        assert text.index("Question:") < text.index("### Table: customers") < text.index("### Table: orders")


def test_labels_match_duckdb_subset_sizes():
    for inst in _insts():
        lab = row_labels(inst)
        s = inst["subset_sizes"]
        assert lab["both"].sum() == s["customers+orders+products"]
        assert lab["c"].sum() == s["customers+orders"] and lab["p"].sum() == s["orders+products"]
        assert set(lab["control"]) <= {0, 1}

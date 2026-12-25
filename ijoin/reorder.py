"""Table-order control: the same pairs with the tables shown in a different order.

B-swap twins share M_min and the near-miss total and differ only in which side is large;
with customers listed first, the low twin is the one whose prompt-order plan is small. Listing
products first reverses that, while the tables, question and gold answer stay the same. A
model that follows the prompt's order should show the opposite B-swap gap here.

    python -m ijoin.reorder --instances data/balance/b_swap.jsonl --order products,orders,customers \
        --out data/balance/b_swap_rev.jsonl
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .generate import check_twins
from .groundtruth import analyze
from .prompts import build_prompt, count_tokens
from .run import load_jsonl


def reorder(inst: dict, order: list[str], tag: str) -> dict:
    out = {k: v for k, v in inst.items() if k not in ("plans", "subset_sizes")}
    assert sorted(order) == sorted(inst["table_order"])
    out.update({"table_order": order, "surface_plan": order, "pair_type": inst["pair_type"] + "-" + tag,
                "pair_id": inst["pair_id"] + tag.upper(),
                "instance_id": inst["instance_id"].replace(inst["pair_id"], inst["pair_id"] + tag.upper())})
    out.update(analyze(out))
    assert out["answer"] == inst["answer"] and out["M_min"] == inst["M_min"]
    prompt = build_prompt(out, "direct")
    out["n_chars"], out["n_tokens"] = len(prompt), count_tokens(prompt)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--instances", default="data/balance/b_swap.jsonl")
    ap.add_argument("--order", default="products,orders,customers")
    ap.add_argument("--tag", default="rev")
    ap.add_argument("--out", default="data/balance/b_swap_rev.jsonl")
    args = ap.parse_args()
    order = args.order.split(",")
    insts = [reorder(i, order, args.tag) for i in load_jsonl(args.instances)]
    by_pair = {}
    for i in insts:
        by_pair.setdefault(i["pair_id"], {})[i["twin"]] = i
    for p in by_pair.values():
        check_twins(p["low"], p["high"])
    flipped = sum(p["low"]["M_surface"] > p["high"]["M_surface"] for p in by_pair.values())
    out = Path(args.out)
    with out.open("w", encoding="utf-8") as fh:
        for i in insts:
            fh.write(json.dumps(i) + "\n")
    print(f"wrote {len(insts)} instances -> {out}; prompt-order plan now larger on the LOW twin in "
          f"{flipped}/{len(by_pair)} pairs")


if __name__ == "__main__":
    main()

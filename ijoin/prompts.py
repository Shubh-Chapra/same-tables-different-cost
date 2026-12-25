"""Serialization, prompt construction and answer parsing."""
from __future__ import annotations

import re

import tiktoken

_ENC = tiktoken.get_encoding("o200k_base")

MODE_INSTRUCTIONS = {
    "direct": "Do not explain or show any work. Reply with exactly one line of the form:\nFinal answer: <integer>",
    "cot": "Work through the problem step by step, then finish with a line of the form:\nFinal answer: <integer>",
}


def render_table(name: str, table: dict) -> str:
    cols = table["columns"]
    lines = [f"### Table: {name}", "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(v) for v in row) + " |" for row in table["rows"]]
    return "\n".join(lines)


def render_tables(inst: dict) -> str:
    return "\n\n".join(render_table(n, inst["tables"][n]) for n in inst["table_order"])


def build_prompt(inst: dict, mode: str, variant: str = "full") -> str:
    """variant 'no-tables' is a control: same question, tables withheld. Both twins of a pair
    then get an identical prompt, so accuracy shows what can be guessed without reading data."""
    if variant == "no-tables":
        names = ", ".join(inst["table_order"])
        return (
            f"A small relational database has {len(inst['table_order'])} tables ({names}), but their "
            "contents are not available to you. Give your best guess.\n\n"
            f"Question: {inst['question']}\n\n"
            f"{MODE_INSTRUCTIONS[mode]}"
        )
    hint = f"{inst['hint']}\n\n" if inst.get("hint") else ""  # plan-steering sets (ijoin.steer) only
    return (
        f"You are given a small relational database with {len(inst['table_order'])} tables. "
        "Answer the question using only the data below.\n\n"
        f"{render_tables(inst)}\n\n"
        f"Question: {inst['question']}\n\n"
        f"{hint}"
        f"{MODE_INSTRUCTIONS[mode]}"
    )


def count_tokens(text: str) -> int:
    return len(_ENC.encode(text))


_FINAL = re.compile(r"final\s*answer\s*[:：]?\s*[*_`$\\{}\s]*(?:boxed\{)?\s*(-?\d+)", re.IGNORECASE)
_INT = re.compile(r"-?\d+")


def parse_answer(text: str | None, mode: str) -> int | None:
    """Last 'Final answer: N'; in direct mode fall back to a lone integer reply."""
    if not text:
        return None
    try:  # int() raises ValueError on digit runs over 4300 chars (degenerate model output)
        hits = _FINAL.findall(text)
        if hits:
            return int(hits[-1])
        if mode == "direct":
            ints = _INT.findall(text.strip())
            if len(ints) == 1:
                return int(ints[0])
    except ValueError:
        return None
    return None

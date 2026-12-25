"""Query models on generated instances through OpenRouter and log every response.

Responses are appended to a JSONL file keyed by (model, mode, instance_id); re-running
the same command resumes and skips finished jobs (failed ones are retried).

    export OPENROUTER_API_KEY=...
    python -m ijoin.run --estimate                       # cost estimate, no calls
    python -m ijoin.run --limit-pairs 10                 # smoke / calibration run
    python -m ijoin.run --max-usd 40                     # full pilot
    python -m ijoin.run --mock --out results/mock/responses.jsonl   # offline pipeline test
    python -m ijoin.run --config config/local.json --base-url http://localhost:8000/v1  # local vLLM
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests

from .prompts import build_prompt, parse_answer

OPENROUTER = "https://openrouter.ai/api/v1"


def load_jsonl(path) -> list[dict]:
    path = Path(path)
    if not path.exists():
        return []
    rows = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:  # a run killed mid-write leaves one cut-off line; redo that job
                print(f"warning: skipping unreadable line in {path}", flush=True)
    return rows


def select_instances(instances, limit_pairs):
    if not limit_pairs:
        return instances
    keep = sorted({i["pair_id"] for i in instances})[:limit_pairs]
    return [i for i in instances if i["pair_id"] in keep]


def jobs_for(cfg, instances, models, modes):
    for m in cfg["models"]:
        if models and m["id"] not in models:
            continue
        for mode, settings in cfg["modes"][m["kind"]].items():
            if mode.startswith("_") or (modes and mode not in modes):
                continue
            for inst in instances:
                yield m, mode, settings, inst


def call_openai_compatible(client, model, settings, prompt, openrouter=True):
    """OpenRouter or any local OpenAI-compatible server (vLLM, Ollama, llama.cpp)."""
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": settings["max_tokens"]}
    if "temperature" in settings:
        body["temperature"] = settings["temperature"]
    extra = dict(settings.get("extra_body", {}))  # e.g. vLLM: {"chat_template_kwargs": {"enable_thinking": false}}
    if openrouter:
        extra["usage"] = {"include": True}
    if "reasoning" in settings:
        extra["reasoning"] = settings["reasoning"]
    t0 = time.time()
    resp = client.chat.completions.create(**body, extra_body=extra or None)
    msg = resp.choices[0].message
    usage = resp.usage
    details = getattr(usage, "completion_tokens_details", None)
    msg_extra = msg.model_extra or {}
    return {
        "content": msg.content,
        "reasoning": msg_extra.get("reasoning") or msg_extra.get("reasoning_content"),
        "finish_reason": resp.choices[0].finish_reason,
        "served_model": resp.model,
        "provider": (resp.model_extra or {}).get("provider"),
        "prompt_tokens": usage.prompt_tokens,
        "completion_tokens": usage.completion_tokens,
        "reasoning_tokens": getattr(details, "reasoning_tokens", None) if details else None,
        "cost": (usage.model_extra or {}).get("cost") if openrouter else 0.0,
        "latency_s": round(time.time() - t0, 2),
    }


_TOKENIZERS: dict = {}
_TOK_LOCK = threading.Lock()
FORCE_ANSWER = "\n\nI have run out of thinking time, so I will give my best answer now.\n</think>\n\nFinal answer:"


def _chat_prompt(model, prompt, settings):
    """The exact text the server's chat template would build, so the raw-completions calls below
    see the same prompt (including any default system message) as the chat endpoint."""
    from transformers import AutoTokenizer
    with _TOK_LOCK:
        if model not in _TOKENIZERS:
            _TOKENIZERS[model] = AutoTokenizer.from_pretrained(model)
    kw = settings.get("extra_body", {}).get("chat_template_kwargs", {})
    return _TOKENIZERS[model].apply_chat_template([{"role": "user", "content": prompt}], tokenize=False,
                                                  add_generation_prompt=True, **kw)


def call_budget(client, model, settings, prompt):
    """Budget forcing for thinking models (local vLLM only). Generate at most settings['budget']
    tokens; if the model is still thinking, close the thinking block and ask for the answer; if it
    closed its thinking but was cut off before answering, ask for the answer. Stage-2 decoding is
    greedy and limited to a few tokens, so it only reads out an answer, it does not keep reasoning."""
    base = _chat_prompt(model, prompt, settings)
    samp = {k: v for k, v in settings.get("extra_body", {}).items() if k != "chat_template_kwargs"}
    samp["skip_special_tokens"] = False  # keep <think>/</think> visible even where they are special tokens
    t0 = time.time()
    r1 = client.completions.create(model=model, prompt=base, max_tokens=settings["budget"],
                                   temperature=settings.get("temperature", 0), extra_body=samp)
    text1, fin1 = r1.choices[0].text, r1.choices[0].finish_reason
    toks = r1.usage.completion_tokens
    forced = None
    if "</think>" in text1 and fin1 != "length":
        reasoning, content = text1.split("</think>", 1)
    else:
        if "</think>" in text1:
            forced, suffix = "answer_cut", "\n\nFinal answer:"
        else:
            forced, suffix = "thinking_cut", FORCE_ANSWER
        r2 = client.completions.create(model=model, prompt=base + text1 + suffix, max_tokens=12, temperature=0,
                                       extra_body={"skip_special_tokens": False})
        toks += r2.usage.completion_tokens
        reasoning = text1.split("</think>", 1)[0]
        content = "Final answer:" + r2.choices[0].text
    return {
        "content": content, "reasoning": reasoning, "finish_reason": fin1, "forced": forced,
        "served_model": r1.model, "provider": "vllm", "prompt_tokens": r1.usage.prompt_tokens,
        "completion_tokens": toks, "reasoning_tokens": None, "cost": 0.0,
        "latency_s": round(time.time() - t0, 2),
    }


def call_anthropic(client, model, settings, prompt, price):
    """Claude API. No temperature/top_p (rejected by the 5.5 models) and no refusal fallback, so
    the served model is always the one named; a safety refusal shows up as finish_reason='refusal'."""
    kw = {"model": model, "max_tokens": settings["max_tokens"],
          "messages": [{"role": "user", "content": prompt}]}
    if "thinking" in settings:
        kw["thinking"] = settings["thinking"]
    if "effort" in settings:
        kw["output_config"] = {"effort": settings["effort"]}
    t0 = time.time()
    resp = client.messages.create(**kw)
    text = "".join(b.text for b in resp.content if b.type == "text")
    u = resp.usage
    return {
        "content": text,
        "reasoning": None,
        "finish_reason": resp.stop_reason,
        "served_model": resp.model,
        "provider": "anthropic",
        "prompt_tokens": u.input_tokens,
        "completion_tokens": u.output_tokens,  # includes thinking tokens
        "reasoning_tokens": None,
        "cost": (u.input_tokens * price["in"] + u.output_tokens * price["out"]) / 1e6,
        "latency_s": round(time.time() - t0, 2),
    }


def call_mock(model, inst, mode):
    """Synthetic responder for testing the pipeline: 'mock/sensitive' degrades with M_min,
    'mock/flat' does not. Never use its output as data."""
    rng = random.Random(f"{model}|{mode}|{inst['instance_id']}")
    if model == "mock/sensitive":
        p = 0.95 - 0.12 * math.log2(inst["M_min"])
    else:
        p = 0.6
    ans = inst["answer"] if rng.random() < p else inst["answer"] + rng.choice([-2, -1, 1, 2, 3])
    return {"content": f"Final answer: {ans}", "reasoning": None, "finish_reason": "stop",
            "served_model": model, "provider": "mock", "prompt_tokens": inst["n_tokens"],
            "completion_tokens": 5, "reasoning_tokens": 0, "cost": 0.0, "latency_s": 0.0}


def estimate(cfg, instances, models, modes):
    if all("price" in m for m in cfg["models"] if not models or m["id"] in models):
        prices = {}  # prices come from the config (--anthropic); no OpenRouter call needed
    else:
        prices = {m["id"]: m["pricing"] for m in requests.get(f"{OPENROUTER}/models", timeout=30).json()["data"]}
    total = 0.0
    print(f"{'model':45s} {'mode':7s} {'calls':>6s} {'in_tok':>10s} {'out_tok':>10s} {'usd':>8s}")
    for m in cfg["models"]:
        if models and m["id"] not in models:
            continue
        pr = prices.get(m["id"])
        if "price" in m:
            pr = {"prompt": m["price"]["in"] / 1e6, "completion": m["price"]["out"] / 1e6}
        if pr is None:
            print(f"{m['id']:45s} NOT FOUND on OpenRouter")
            continue
        for mode, s in cfg["modes"][m["kind"]].items():
            if mode.startswith("_") or (modes and mode not in modes):
                continue
            n = len(instances)
            tin = sum(i["n_tokens"] for i in instances)
            tout = n * s["est_output_tokens"]
            usd = tin * float(pr["prompt"]) + tout * float(pr["completion"])
            total += usd
            print(f"{m['id']:45s} {mode:7s} {n:6d} {tin:10d} {tout:10d} {usd:8.2f}")
    print(f"estimated total: ${total:.2f}  (output-token estimates come from config; reasoning length varies a lot)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--instances", default="data/pilot/instances.jsonl")
    ap.add_argument("--config", default="config/pilot.json")
    ap.add_argument("--out", default="results/pilot/responses.jsonl")
    ap.add_argument("--models", default="", help="comma list of model ids (default: all in config)")
    ap.add_argument("--modes", default="", help="comma list: direct,cot (default: all)")
    ap.add_argument("--limit-pairs", type=int, default=0, help="only the first N pairs")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--max-usd", type=float, default=50.0, help="stop submitting once spend reaches this")
    ap.add_argument("--retries", type=int, default=5)
    ap.add_argument("--estimate", action="store_true", help="print a cost estimate and exit")
    ap.add_argument("--mock", action="store_true", help="use mock/sensitive and mock/flat instead of the API")
    ap.add_argument("--prompt-variant", choices=["full", "no-tables"], default="full",
                    help="'no-tables' is the memorisation/guessing control: the question without the tables")
    ap.add_argument("--base-url", default="",
                    help="local OpenAI-compatible server instead of OpenRouter, e.g. http://localhost:8000/v1 (vLLM)")
    ap.add_argument("--anthropic", action="store_true",
                    help="call the Claude API (needs ANTHROPIC_API_KEY; model prices come from the config)")
    args = ap.parse_args()

    cfg = json.loads(Path(args.config).read_text())
    if args.mock:
        cfg = {"models": [{"id": "mock/sensitive", "kind": "mock"}, {"id": "mock/flat", "kind": "mock"}],
               "modes": {"mock": {"direct": {}, "cot": {}}}}
    instances = select_instances(load_jsonl(args.instances), args.limit_pairs)
    models = set(filter(None, args.models.split(",")))
    modes = set(filter(None, args.modes.split(",")))

    if args.estimate:
        estimate(cfg, instances, models, modes)
        return

    client = None
    if args.anthropic:
        import anthropic
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise SystemExit("set ANTHROPIC_API_KEY first")
        client = anthropic.Anthropic(max_retries=2, timeout=900)
    elif args.base_url:
        from openai import OpenAI
        client = OpenAI(base_url=args.base_url, api_key=os.environ.get("LOCAL_API_KEY", "local"), max_retries=0, timeout=1800)
    elif not args.mock:
        from openai import OpenAI
        key = os.environ.get("OPENROUTER_API_KEY")
        if not key:
            raise SystemExit("set OPENROUTER_API_KEY first (or pass --base-url for a local server)")
        client = OpenAI(base_url=OPENROUTER, api_key=key, max_retries=0, timeout=600)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and out.stat().st_size and not out.read_bytes().endswith(b"\n"):
        with out.open("a", encoding="utf-8") as fh:  # keep the next record off a cut-off line
            fh.write("\n")
    done = {(r["model"], r["mode"], r["instance_id"]) for r in load_jsonl(out) if not r.get("error")}
    todo = [j for j in jobs_for(cfg, instances, models, modes) if (j[0]["id"], j[1], j[3]["instance_id"]) not in done]
    print(f"{len(todo)} jobs to run ({len(done)} already done) -> {out}")

    lock = threading.Lock()
    state = {"spent": 0.0, "n": 0, "errors": 0, "stop": False}

    def work(job):
        m, mode, settings, inst = job
        if state["stop"]:
            return
        prompt_mode = settings.get("prompt", mode)  # a mode may reuse another mode's prompt (e.g. cot at low effort)
        prompt = build_prompt(inst, prompt_mode, args.prompt_variant)
        rec = {"model": m["id"], "kind": m["kind"], "mode": mode, "instance_id": inst["instance_id"],
               "variant": args.prompt_variant,
               "pair_id": inst["pair_id"], "twin": inst["twin"],
               "settings": {k: v for k, v in settings.items() if k != "est_output_tokens"},
               "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")}
        for attempt in range(args.retries + 1):
            try:
                if args.mock:
                    rec.update(call_mock(m["id"], inst, mode))
                elif args.anthropic:
                    rec.update(call_anthropic(client, m["id"], settings, prompt, m["price"]))
                elif "budget" in settings:
                    if not args.base_url:
                        raise SystemExit("budget modes need a local vLLM server (--base-url)")
                    rec.update(call_budget(client, m["id"], settings, prompt))
                else:
                    rec.update(call_openai_compatible(client, m["id"], settings, prompt, openrouter=not args.base_url))
                rec.pop("error", None)
                break
            except Exception as e:  # network, rate limit, provider errors
                rec["error"] = f"{type(e).__name__}: {e}"[:500]
                time.sleep(min(60, 2 ** attempt + random.random()))
        rec["pred"] = parse_answer(rec.get("content"), prompt_mode)
        rec["correct"] = rec["pred"] == inst["answer"]
        with lock:
            with out.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec) + "\n")
            state["n"] += 1
            state["errors"] += bool(rec.get("error"))
            state["spent"] += rec.get("cost") or 0.0
            if state["spent"] >= args.max_usd and not state["stop"]:
                state["stop"] = True
                print(f"budget ${args.max_usd} reached; stopping (re-run with a higher --max-usd to continue)")
            if state["n"] % 50 == 0 or state["n"] == len(todo):
                print(f"  {state['n']}/{len(todo)} done, errors={state['errors']}, spent=${state['spent']:.2f}", flush=True)

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        for f in as_completed([ex.submit(work, j) for j in todo]):
            try:
                f.result()
            except Exception as e:  # one bad response must not stop a multi-hour run
                state["errors"] += 1
                print(f"  worker failed, job skipped: {type(e).__name__}: {str(e)[:200]}", flush=True)
    print(f"finished: {state['n']} responses, {state['errors']} errors, ${state['spent']:.2f}")
    if state["n"] and state["errors"] == state["n"]:
        raise SystemExit("every request failed; see the 'error' field in the output")  # lets Slurm afterok stop a chain


if __name__ == "__main__":
    main()

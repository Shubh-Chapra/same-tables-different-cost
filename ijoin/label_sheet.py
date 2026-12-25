"""Human validation of the trace heuristics in ijoin/traces.py.

make   samples step-by-step traces (stratified by model and twin, half of them wrong where
       possible) and writes a self-contained HTML sheet. The heuristic's labels are kept out of
       the sheet so the labeller is blind to them; they go to sample.csv next to it.
agree  reads the CSV exported from the sheet and reports agreement with the heuristic.

    python -m ijoin.label_sheet make --out results/labels
    python -m ijoin.label_sheet agree --labels results/labels/labels.csv --out results/labels
"""
from __future__ import annotations

import argparse
import glob
import html
import json
import random
import re
from pathlib import Path

import pandas as pd

from .run import load_jsonl
from .traces import ORDER_RE, row_sets, trace_row

MODELS = ["Qwen/Qwen2.5-72B-Instruct-AWQ", "Qwen/Qwen3-32B", "microsoft/Phi-4-reasoning", "microsoft/phi-4"]
PLANS = [("customer-first", "Customers first: finds the target customers, then their orders"),
         ("second-filter-first", "Products first: finds the target products, then their orders"),
         ("full-scan", "Goes through (nearly) all orders"),
         ("mixed", "Mixes strategies or switches part-way"),
         ("sparse", "Writes too few rows to tell")]
ERRORS = ["answer correct", "missed a matching order", "counted a non-matching order", "misread a filter",
          "invented an order", "counting / arithmetic slip", "other"]
MAX_CHARS = 20000


def sample(instances, patterns, per_model, seed):
    inst = {i["instance_id"]: i for i in load_jsonl(instances)}
    rows = [r for p in patterns for f in glob.glob(p) for r in load_jsonl(f)
            if r["mode"] == "cot" and not r.get("error") and r["model"] in MODELS]
    rng = random.Random(seed)
    picked = []
    for model in MODELS:
        for twin in ("low", "high"):
            pool = [r for r in rows if r["model"] == model and r["twin"] == twin]
            wrong = [r for r in pool if not r.get("correct")]
            right = [r for r in pool if r.get("correct")]
            k = per_model // 2
            n_wrong = min(len(wrong), (k + 1) // 2)
            picked += rng.sample(wrong, n_wrong) + rng.sample(right, min(len(right), k - n_wrong))
    rng.shuffle(picked)
    return [(r, inst[r["instance_id"]]) for r in picked]


def highlight(text, s):
    def colour(m):
        oid = m.group()
        cls = ("hit" if oid in s["S_ans"] else "nc" if oid in s["S_C"] else "np" if oid in s["S_2"]
               else "other" if oid in s["all"] else "fake")
        return f'<span class="{cls}">{oid}</span>'
    return ORDER_RE.sub(colour, html.escape(text))


def card(n, r, i):
    s = row_sets(i)
    text = ((r.get("reasoning") or "") + "\n" + (r.get("content") or "")).strip()
    cut = len(text) > MAX_CHARS
    text = text[:MAX_CHARS]
    plans = "".join(f'<label><input type="radio" name="plan-{n}" value="{v}"> {d}</label>' for v, d in PLANS)
    errs = "".join(f'<option value="{e}">{e}</option>' for e in ERRORS)
    fmt = lambda ids: ", ".join(sorted(ids)) or "none"
    return f"""
<section class="card" data-n="{n}" data-id="{html.escape(r['model'] + '|' + r['instance_id'])}">
  <h2>Trace {n} <small>{html.escape(i['question'])}</small></h2>
  <div class="facts">
    <div><b>Target customers</b> {fmt(s['target_c'])}</div>
    <div><b>Orders that count</b> <span class="hit">{fmt(s['S_ans'])}</span> &nbsp; gold answer <b>{i['answer']}</b>,
         model said <b>{r.get('pred')}</b></div>
    <div><b>Target customers' other orders</b> <span class="nc">{len(s['S_C'] - s['S_2'])}</span> &nbsp;
         <b>target products' other orders</b> <span class="np">{len(s['S_2'] - s['S_C'])}</span></div>
  </div>
  <pre>{highlight(text, s)}{'<em>... trace cut for display</em>' if cut else ''}</pre>
  <fieldset><legend>1. Which plan does the model follow?</legend>{plans}</fieldset>
  <fieldset><legend>2. Does it write order IDs that are not in the table?</legend>
    <label><input type="radio" name="fake-{n}" value="yes"> yes</label>
    <label><input type="radio" name="fake-{n}" value="no"> no</label></fieldset>
  <fieldset><legend>3. If the answer is wrong, the first mistake</legend><select name="err-{n}">{errs}</select></fieldset>
  <fieldset><legend>Notes (optional)</legend><input type="text" name="note-{n}"></fieldset>
</section>"""


PAGE = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Trace Labelling</title><style>
:root{--bg:#fbfbf8;--fg:#1d2433;--muted:#5b6475;--card:#fff;--line:#d9dce3}
@media (prefers-color-scheme:dark){:root{--bg:#15181e;--fg:#e8eaee;--muted:#a3abb9;--card:#1d2129;--line:#343a46}}
body{background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif;margin:0;padding:16px}
main{max-width:980px;margin:auto} h1{font-size:22px} h2{font-size:17px;margin:0 0 8px} h2 small{color:var(--muted);font-weight:400}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;margin:16px 0}
.facts{display:grid;gap:4px;margin-bottom:8px;font-size:14px}
pre{white-space:pre-wrap;max-height:420px;overflow:auto;border:1px solid var(--line);border-radius:6px;padding:10px;font-size:13px}
fieldset{border:none;padding:4px 0;margin:0} legend{font-weight:600} label{display:block}
input[type=text]{width:100%;box-sizing:border-box;padding:6px}
.hit{background:#2e9b5b;color:#fff;border-radius:3px;padding:0 2px}.nc{background:#2f6fd6;color:#fff;border-radius:3px;padding:0 2px}
.np{background:#d98a1c;color:#fff;border-radius:3px;padding:0 2px}.other{background:#8a93a3;color:#fff;border-radius:3px;padding:0 2px}
.fake{background:#d33b3b;color:#fff;border-radius:3px;padding:0 2px}
.bar{position:sticky;top:0;background:var(--bg);padding:8px 0;border-bottom:1px solid var(--line);display:flex;gap:12px;align-items:center;flex-wrap:wrap}
button{padding:8px 14px;font-size:15px}
</style></head><body><main>
<h1>Trace labelling ({n} traces)</h1>
<p>Read each trace and answer three questions. Order IDs are coloured:
<span class="hit">counts</span> <span class="nc">target customer, wrong product</span>
<span class="np">target product, wrong customer</span> <span class="other">other real order</span>
<span class="fake">not in the table</span>. Your answers are saved in this browser as you go;
press <b>Save labels</b> at the end and keep the CSV it downloads.</p>
<div class="bar"><button id="save">Save labels (CSV)</button><span id="done"></span></div>
{cards}
</main><script>
const KEY='trace-labels-v1';
function load(){{try{{return JSON.parse(localStorage.getItem(KEY)||'{{}}')}}catch(e){{return {{}}}}}}
function store(v){{try{{localStorage.setItem(KEY,JSON.stringify(v))}}catch(e){{}}}}
const state=load();
document.querySelectorAll('input,select').forEach(el=>{{
  const v=state[el.name];
  if(v!==undefined){{ if(el.type==='radio') el.checked=(el.value===v); else el.value=v; }}
  el.addEventListener('change',()=>{{state[el.name]=el.value;store(state);count();}});
  el.addEventListener('input',()=>{{if(el.type==='text'){{state[el.name]=el.value;store(state);}}}});
}});
function count(){{const c=[...document.querySelectorAll('.card')].filter(s=>state['plan-'+s.dataset.n]).length;
  document.getElementById('done').textContent=c+' of {n} labelled';}}
count();
document.getElementById('save').onclick=()=>{{
  const q=s=>'"'+String(s??'').replace(/"/g,'""')+'"';
  const rows=[['n','id','plan','invented_ids','first_error','note'].join(',')];
  document.querySelectorAll('.card').forEach(s=>{{const n=s.dataset.n;
    rows.push([n,q(s.dataset.id),q(state['plan-'+n]),q(state['fake-'+n]),q(state['err-'+n]||'answer correct'),q(state['note-'+n])].join(','));}});
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([rows.join('\\n')],{{type:'text/csv'}}));
  a.download='labels.csv';a.click();
}};
</script></body></html>"""


def make(args):
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    picked = sample(args.instances, args.responses, args.per_model, args.seed)
    cards = "".join(card(n + 1, r, i) for n, (r, i) in enumerate(picked))
    page = PAGE.replace("{{", "{").replace("}}", "}").replace("{n}", str(len(picked))).replace("{cards}", cards)
    (out / "label_sheet.html").write_text(page, encoding="utf-8")
    heur = pd.DataFrame([{"n": n + 1, "id": r["model"] + "|" + r["instance_id"], **trace_row(r, i)}
                         for n, (r, i) in enumerate(picked)])
    heur.to_csv(out / "sample.csv", index=False)
    print(f"{len(picked)} traces -> {out / 'label_sheet.html'} (heuristic labels in {out / 'sample.csv'})")
    print(heur.groupby(["model", "twin", "correct"]).size().to_string())


def agree(args):
    out = Path(args.out)
    lab = pd.read_csv(args.labels)
    heur = pd.read_csv(out / "sample.csv")
    d = heur.merge(lab, on=["n", "id"], suffixes=("_heur", "_human"))
    d = d[d["plan_human"].notna()]
    d["plan_agree"] = d["plan_heur"] == d["plan_human"]
    d["invented_agree"] = (d["invented_ids"] > 0) == (d["invented_ids_human"] == "yes")
    conf = pd.crosstab(d["plan_heur"], d["plan_human"])
    errs = d[~d["correct"]]["first_error"].value_counts()
    lines = ["# Trace labels: heuristic vs human", "",
             f"- labelled traces: {len(d)}",
             f"- plan agreement: {d['plan_agree'].mean():.0%} ({d['plan_agree'].sum()}/{len(d)})",
             f"- invented-ID agreement: {d['invented_agree'].mean():.0%} ({d['invented_agree'].sum()}/{len(d)})", "",
             "## Plan: heuristic (rows) x human (columns)", "", conf.to_markdown(), "",
             "## First mistake in wrong answers (human)", "", errs.to_markdown(), ""]
    (out / "agreement.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("--instances", default="data/pilot/instances.jsonl")
    m.add_argument("--responses", nargs="+", default=["results/local/*.jsonl"])
    m.add_argument("--per-model", type=int, default=10)
    m.add_argument("--seed", type=int, default=7)
    m.add_argument("--out", default="results/labels")
    a = sub.add_parser("agree")
    a.add_argument("--labels", required=True)
    a.add_argument("--out", default="results/labels")
    args = ap.parse_args()
    make(args) if args.cmd == "make" else agree(args)


if __name__ == "__main__":
    main()

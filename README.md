# Same Tables, Same Answer, Different Cost — reproducibility package

Code, generated data, every model response and the analysis scripts for the PVLDB Experiment, Analysis &
Benchmark paper *Same Tables, Same Answer, Different Cost: Intermediate Result Size in LLM Query Evaluation*.

The paper asks whether the size of a join query's intermediate results changes an LLM's accuracy when the
LLM evaluates the query itself over tables serialized in its prompt. We build **minimal pairs** of in-context
databases that have identical column contents (so identical prompts in length and characters), the same
query and the same answer, but different intermediate result sizes; every plan's cardinalities are computed
by DuckDB.

Everything needed to recompute the paper's numbers from the stored responses runs on a laptop in minutes to
an hour (bootstrap intervals are the slow part). Re-querying the models needs GPUs (open-weight models,
served with vLLM) or an OpenRouter key (Claude models).

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate      # Python 3.11-3.13
pip install -r requirements.txt
python -m pytest -q                                      # 52 tests: pair invariants, generators, analyses
python -m ijoin.pooled                                   # pooled odds ratios behind the main results
```

## Layout

| Path | Contents |
|---|---|
| `ijoin/` | generators, DuckDB ground truth, prompts, model runner, analyses (one module per experiment) |
| `tests/` | invariants re-checked independently of DuckDB (answers recomputed with pandas, equal column multisets and token counts, ratio constraints, near-miss totals, shortcut guard) and synthetic-responder checks of every analysis |
| `data/<set>/` | generated instances (JSON Lines, one instance per line, with tables, query, SQL, gold answer and every plan's intermediate cardinalities); `*.params.json` records the generator arguments |
| `results/<set>/` | raw model responses (`<model>.jsonl`, one response per line) and the analysis outputs (`summary.md`, CSV files) |
| `config/` | models and decoding settings: `local.json` (open-weight models via vLLM), `pilot.json` and `frontier.json` (API models via OpenRouter) |
| `cluster/` | Slurm scripts used to serve open-weight models with vLLM and run them |
| `PREDICTIONS_*.md`, `RESULTS_*.md` | predictions written before each later round of experiments, and the results checked against them |

## Instance and response format

An instance (`data/**/*.jsonl`) holds `instance_id`, `pair_id`, `twin` (`low`/`high`), `pair_type`, `tables`
(columns and rows per table), `filters`, `question`, `sql`, `answer`, `M_min`, `M_surface`, `M_late_*`,
`plans` (every left-deep plan with its intermediate sizes) and `n_tokens`. The prompt is rebuilt
deterministically by `ijoin.prompts.build_prompt(instance, mode)`.

A response (`results/**/<model>.jsonl`) holds `model`, `mode`, `instance_id`, the full `response` text,
the parsed answer, `correct`, token counts (`prompt_tokens`, `completion_tokens`, reasoning tokens where
reported) and `error` (null on success). The analyses keep the latest successful response per
(model, mode, instance).

## Data sets

All generators are deterministic from their seed.

| Set | Generate | Paper |
|---|---|---|
| Pilot (200 pairs) | `python -m ijoin.generate --pairs 200 --seed 0 --out data/pilot/instances.jsonl` | §6.1 |
| Two-table control (100) | `python -m ijoin.generate --pairs 100 --seed 1 --schemas chain2 --out data/pilot_control/instances.jsonl` | §6.2 |
| A-balanced (150) | `python -m ijoin.generate_balance --family A-balanced --pairs 150 --seed 10 --out data/balance/a_balanced.jsonl` | §6.3 |
| B-swap (150) | `python -m ijoin.generate_balance --family B-swap --pairs 150 --seed 11 --out data/balance/b_swap.jsonl` | §6.3 |
| Reversed table order | `python -m ijoin.reorder` | §6.3 |
| School schema | `generate_balance --domain school` (arguments in `data/school/*.params.json`) | §6.3 |
| Dose bands | `generate_balance --min-ratio/--max-ratio` (arguments in `data/dose/*.params.json`) | §6.3 |
| SUM, 4-table star | `python -m ijoin.generate_ext --kind sum --pairs 150 --seed 40 --out data/ext/sum.jsonl`; `--kind star4 --seed 41 --out data/ext/star4.jsonl` | §6.4 |
| BIRD (174 questions) | `python -m ijoin.bird build --out data/bird/bird.jsonl` (needs BIRD dev in `data/bird_raw/`, see below) | §6.4 |
| Plan steering | `python -m ijoin.steer build` | §6.5 |
| Materialization | `python -m ijoin.materialize build` | §6.6 |
| Repeated sampling | `python -m ijoin.repeat build` | §6.3 |
| Larger tables (frontier) | `generate_balance` with a scale factor (arguments in `data/scale/*.params.json`) | §6.7 |

`data/balance/balance_all.jsonl` is `a_balanced.jsonl` followed by `b_swap.jsonl`; `data/ext/ext_all.jsonl`
is `sum.jsonl` followed by `star4.jsonl`.

## Reproducing the paper's numbers from the stored responses

| Paper | Command | Output |
|---|---|---|
| Pilot table, Fig. 1 (pilot panel) | `python -m ijoin.analyze --instances data/pilot/instances.jsonl --responses "results/local/*.jsonl" --outdir results/local` | `results/local/summary.md` |
| Two-table control | `python -m ijoin.analyze --instances data/pilot_control/instances.jsonl --responses "results/control/*.jsonl" --outdir results/control` | `results/control/` |
| No-tables check | `python -m ijoin.analyze --instances data/pilot/instances.jsonl --responses "results/notables/*.jsonl" --outdir results/notables` | `results/notables/` |
| Traces table | `python -m ijoin.traces` | `results/traces_local/` |
| Near-miss table, Fig. 1 | `python -m ijoin.analyze --instances data/balance/balance_all.jsonl --responses "results/balance/*.jsonl" --outdir results/balance` (likewise `balance_new`, `balance_rev`, `school`) | `results/<set>/summary.md` |
| Pooled ORs (near-miss, school, reversed, dose, new families, SUM, star), capped thinking | `python -m ijoin.pooled` | `results/pooled/summary.md` |
| BIRD | `python -m ijoin.bird_analyze` | `results/bird/summary.md` |
| Plan steering | `python -m ijoin.steer analyze` | `results/steer/summary.md` |
| Materialization | `python -m ijoin.materialize analyze` | `results/materialize/summary.md` |
| Repeated sampling | `python -m ijoin.repeat analyze` | `results/repeat/summary.md` |
| Output tokens, Fig. 2 | `python -m ijoin.tokens` | `results/tokens/` |
| Figures | `python -m ijoin.figures --out figures` | `figures/*.pdf` |
| Probing (appendix) | `python -m ijoin.probe analyze --dir results/probe/<model>` (re-extracting features: `python -m ijoin.probe run --model Qwen/Qwen2.5-7B-Instruct ...`, needs a GPU, torch and transformers) | `results/probe/` |

Each `summary.md` in `results/` is the output of the corresponding command at the time of writing.

## Re-running the models

```bash
# open-weight models through a running vLLM (or other OpenAI-compatible) server
python -m ijoin.run --config config/local.json --base-url http://localhost:8000/v1 \
    --models Qwen/Qwen3-32B-AWQ --modes cot --instances data/balance/balance_all.jsonl --out results/balance/qwen3.jsonl

# Claude models through the Claude API (pip install anthropic; export ANTHROPIC_API_KEY=...)
python -m ijoin.run --anthropic --config config/frontier.json --estimate      # cost estimate, no calls
python -m ijoin.run --anthropic --config config/frontier.json \
    --instances data/balance/balance_all.jsonl --out results/frontier_balance/responses.jsonl

# models through OpenRouter (export OPENROUTER_API_KEY=...): config/pilot.json, the default config
```

Claude 5.5 models accept only default sampling, so their runs are not exactly repeatable.

`ijoin.run` resumes: finished responses are skipped and failed ones retried. `--mock` runs two synthetic
responders (one sensitive to intermediate size, one flat) to test the pipeline offline. For open-weight models,
`cluster/pilot.slurm` downloads a model, serves it with vLLM 0.11 and runs it on a set (`INSTANCES`, `OUT`,
`MODELS`, `MODES` environment variables); see `cluster/README.md`. Model versions and decoding settings are in
`config/local.json`. Greedy runs are deterministic only up to vLLM batching effects.

## BIRD

`data/bird/bird.jsonl` contains the 174 questions with the two context databases built for each (rows sampled
from the BIRD development databases). To rebuild it, download the BIRD development set from
https://bird-bench.github.io/ and unpack it into `data/bird_raw/`. BIRD is released under CC BY-SA 4.0, and
so is the derived file `data/bird/bird.jsonl`.

## Licence

Code: MIT (see `LICENSE`). Generated data and model responses: CC BY 4.0, except `data/bird/` (CC BY-SA 4.0,
derived from BIRD). Model responses were produced by the models named in each file and are subject to those
models' terms of use.

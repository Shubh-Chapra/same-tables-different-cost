# Round-5 predictions (written 14 December 2026, before any round-5 run)

Two experiments, built and tested before submission to the cluster (tests/test_round5.py; both analyses
were dry-run on simulated responses). Jobs: `bash cluster/submit_round5.sh`.

## A. Materialization (`ijoin/materialize.py`, data/materialize/materialize.jsonl)

Each of the 600 near-miss instances in two new versions, answers recomputed by DuckDB and unchanged:
**pushdown** (orders reduced to the rows passing the filter of the side the best plan starts from, i.e. the
best plan's intermediate result, M_min rows; customers and products complete) and **random** (orders reduced
to the same number of rows: all join rows plus random others). Baseline **full** = the existing step-by-step
runs of the same models (results/balance, results/balance_new). Models, step by step: Qwen2.5-72B-AWQ, Phi-4,
Llama-3.3-70B-AWQ, Gemma-3-27B; thinking: Qwen3-32B-AWQ, Phi-4-reasoning. One sample per prompt.

- **A1 (primary):** pooled over the six models, accuracy is higher with pushdown than with the full tables:
  within-instance **OR(pushdown vs full) > 1** (conditional logit, interval from resampling whole pairs).
- **A2:** pushdown vs random (same number of rows, same answer rows): **no directional prediction**. Pushdown
  has one filter pre-applied but keeps every near-miss row of the other side; random keeps fewer near-miss
  rows. The contrast separates materialization from shortening the prompt and is reported either way.
- **A3:** A-balanced twin gap under pushdown **> 0** (the materialized intermediate still differs: median
  6 vs 35 rows).
- **A4:** B-swap twins under pushdown both show 8 order rows, so the prompt-order effect should vanish:
  for the four non-reasoning models the **B-swap gap under pushdown is smaller than under the full tables**.

## B. Repeated sampling (`ijoin/repeat.py`, data/repeat/abal_x5.jsonl)

The 300 A-balanced instances, five samples each. Qwen3-32B-AWQ (thinking, temperature 0.6) and
Phi-4-reasoning (0.8) in their usual sampled modes; Qwen2.5-72B-AWQ and Llama-3.3-70B-AWQ step by step at
temperature 0.7 (mode `cot_t07`; their original runs were greedy).

- **B1 (primary):** pooled over the four models, **OR(M_min) < 1** (conditional logit within pair x model x
  sample, interval from resampling whole pairs).
- **B2:** for each model, the original single-sample A-balanced gap lies **inside the 95% interval** of the
  five-sample gap.
- B3 (descriptive): share of instances answered the same way in all five samples.

A result against A1 or B1 is reported as such in the paper.

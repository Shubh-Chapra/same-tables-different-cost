# Round-5 results (predictions: PREDICTIONS_round5.md, written 14 Dec 2026 before any run)

## A. Materialization (analysed 15 Dec 2026)

Six models, step by step, 600 near-miss instances x {pushdown, random} (cluster jobs 22890-22891, 7,200
responses, 0 errors) against the existing full-table step-by-step runs (3,600). Reproduce:
`python -m ijoin.materialize analyze --boot 1000` -> results/materialize/{summary.md, materialize_contrasts.csv,
materialize_gaps.csv}.

### Accuracy (%)

| model | full | pushdown | random |
|---|---:|---:|---:|
| Qwen2.5-72B-AWQ | 34.8 | 77.8 | 74.0 |
| Phi-4 | 40.0 | 82.5 | 82.0 |
| Gemma-3-27B | 47.7 | 86.2 | 87.3 |
| Llama-3.3-70B-AWQ | 62.2 | 92.7 | 94.0 |
| Qwen3-32B-AWQ (thinking) | 79.2 | 99.2 | 98.3 |
| Phi-4-reasoning | 92.0 | 97.8 | 98.3 |

### Within-instance contrasts (conditional logit, CI from resampling whole pairs, 1,000 draws)

| models | contrast | OR | 95% CI |
|---|---|---:|---|
| all six | pushdown vs full | 8.36 | 7.09-10.1 |
| all six | random vs full | 8.32 | 6.94-10.1 |
| all six | pushdown vs random | 1.05 | 0.88-1.26 (p = .58) |
| non-reasoning | pushdown vs random | 1.05 | 0.88-1.26 |
| reasoning | pushdown vs random | 1.12 | 0.55-2.30 |

### Twin gaps (low minus high, points, 95% CI over pairs)

| models | family | full | pushdown | random |
|---|---|---|---|---|
| all six | A-balanced | +4.9 (0.8, 8.8) | +10.6 (7.3, 13.7) | +14.8 (11.8, 18.0) |
| all six | B-swap | +10.8 (6.9, 14.7) | -2.2 (-5.0, 0.4) | +2.1 (-0.4, 4.4) |
| non-reasoning | A-balanced | +3.0 (-2.2, 8.3) | +15.8 (11.5, 20.3) | +21.3 (17.0, 25.7) |
| non-reasoning | B-swap | +16.0 (10.5, 21.3) | -3.0 (-6.7, 0.8) | +3.0 (-0.2, 6.2) |
| reasoning | A-balanced | +8.7 (3.0, 14.0) | 0.0 (-1.7, 1.7) | +1.7 (-0.7, 4.3) |
| reasoning | B-swap | +0.3 (-4.7, 5.7) | -0.7 (-3.0, 1.3) | +0.3 (-1.3, 2.0) |

B-swap gap(pushdown) - gap(full): non-reasoning **-19.0 (-25.2, -12.3)**; all six -13.0 (-17.9, -8.1).

Median output tokens fall with both reduced tables (e.g. Qwen3 4,718 -> 1,550; Phi-4-reasoning 4,614 -> 2,180).

### Against the predictions

- **A1 (primary): confirmed.** OR(pushdown vs full) = 8.36 (7.09-10.1) > 1, and > 1 in each model group.
- **A2 (no direction): pushdown and random do not differ** (OR 1.05, 0.88-1.26). The benefit comes from the
  smaller table, not from the filter being pre-applied: a random table of the same size that contains the
  answer rows helps as much as the best plan's intermediate result.
- **A3: confirmed in direction, with a caveat.** The A-balanced gap under pushdown is +10.6 (7.3-13.7) overall
  and +15.8 for the non-reasoning models; for the reasoning models it is 0 (both twins near ceiling). Under
  materialization the twins' orders tables differ in length (median 6 vs 35 rows), so this gap is a
  table-length contrast, not an equal-token minimal pair; the random control shows the same pattern (+14.8).
- **A4: confirmed.** With both B-swap twins showing the same 8 rows, the non-reasoning prompt-order gap goes
  from +16.0 to -3.0 points (change -19.0, CI -25.2 to -12.3).

### Reading

Handing the model the best plan's intermediate result helps only by making the table shorter: an equally
short table built differently helps equally. At a fixed answer, the difficulty tracks how many rows the model
must scan, which matches the near-miss and steering results. The prompt-order cost of the non-reasoning
models disappears once the twins' tables are equal and small.

Note: the first summary written on the cluster lacked the Llama and Gemma full-table baselines
(results/balance_new was not on scratch); all numbers above are from the local rerun, which includes them.

## B. Repeated sampling (analysed 15 Dec 2026)

The 300 A-balanced instances x 5 samples, four models (jobs 22892-22893; 6,000 responses, 0 errors).
Qwen2.5-72B-AWQ and Llama-3.3-70B-AWQ step by step at temperature 0.7 (`cot_t07`; their original runs were
greedy); Qwen3-32B-AWQ thinking (0.6) and Phi-4-reasoning (0.8) in their usual modes. Reproduce:
`python -m ijoin.repeat analyze --boot 1000` -> results/repeat/{summary.md, repeat_summary.csv}.

| model | acc. low / high | gap [95% CI] | OR per doubling [95% CI] | original single-sample gap | unanimous (%) |
|---|---|---|---|---:|---:|
| Qwen2.5-72B (t=0.7) | 29.5 / 23.6 | +5.9 [0.4, 11.3] | 0.89 [0.78, 0.99] | -3.3 (greedy) | 34.0 |
| Llama-3.3-70B (t=0.7) | 64.5 / 59.3 | +5.2 [-0.9, 11.2] | 0.91 [0.83, 1.02] | +8.7 (greedy) | 28.3 |
| Qwen3-32B thinking | 83.2 / 72.4 | +10.8 [6.0, 15.5] | 0.77 [0.70, 0.86] | +10.7 | 40.3 |
| Phi-4-reasoning | 92.1 / 89.2 | +2.9 [-0.4, 6.3] | 0.86 [0.73, 1.02] | +6.7 | 66.7 |
| **all four** | 67.3 / 61.1 | **+6.2 [3.4, 8.7]** | **0.86 [0.81, 0.92], p = .001** | | |

Gap per sample index (all four models): +7.5, +3.3, +7.2, +5.5, +7.5.

### Against the predictions

- **B1 (primary): confirmed.** Pooled OR 0.86 (0.81-0.92) < 1, matching the single-sample A-balanced estimate
  over all seven open models (0.87). All four per-model ORs are below 1.
- **B2: holds for 2 of 4 models.** The original gap lies inside the five-sample interval for Qwen3-32B (+10.7 in
  [6.0, 15.5]) and Llama (+8.7 in [-0.9, 11.2]); it lies just outside for Phi-4-reasoning (+6.7 vs upper bound
  6.3) and outside for Qwen2.5-72B (-3.3 vs [0.4, 11.3]), whose original run was greedy and whose single-sample
  A-balanced gap was the only negative one among the step-by-step cells. Single-sample cell gaps are therefore
  noisy by several points, as expected from per-cell intervals of +/- 8-10 points; the pooled estimate is stable.
- **B3 (descriptive):** 28-67% of instances are answered the same way (all right or all wrong) in all five samples.

### Reading

The A-balanced effect is not an artifact of one sample or of greedy decoding: averaged over five samples it is
present in every model's direction and pooled at the same size as before. Individual cell gaps move by several
points between samples, which supports drawing conclusions from pooled tests rather than single cells.

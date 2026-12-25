# Plan-steering outcomes (28 November 2026), against PREDICTIONS_steer.md

Predictions committed in 539d3ce before any run. Runs: two chained cluster jobs (Qwen2.5-72B, Phi-4, Llama-3.3-70B,
Gemma-3-27B; then job 20872: Qwen3-32B AWQ, Phi-4-reasoning), 1,200 responses per model, none lost. Numbers from
`python -m ijoin.steer analyze` (results/steer/summary.md); the split by model type is exploratory.

| Prediction | Result | Verdict |
|---|---|---|
| Primary: OR(M_steered) < 1, within instance, pooled | 0.86 (0.82-0.90), p_boot = .001, p_wald = 1e-13, 1,361 informative instance-cells | supported |
| Gap > 0 when told the low twin's small side | A-balanced +10.9, B-swap +15.1 | supported |
| Gap < 0 when told its large side (followed-plan account) | A-balanced +5.4, B-swap -2.4 | partly (B-swap only) |
| Which account fits the A-balanced effect (no prediction made) | non-reasoning: the followed plan; reasoning: the data's M_min | split by model type |
| Compliance reported | non-reasoning 100%, Qwen3 99.7-100%, Phi-4-reasoning 92-97% (coarse check) | reported |
| Best-plan instruction vs unsteered | non-reasoning: within -1 to +7 points of unsteered; other plan 7-16 points lower (Llama +1.5); reasoning models about -6 under either instruction | reported |

Exploratory, by model type (500 pair resamples):

| Models | OR [95% CI] | A-balanced gap small / large side | B-swap gap small / large side |
|---|---|---|---|
| Qwen2.5-72B, Phi-4, Llama-3.3-70B, Gemma-3-27B (step by step) | 0.83 [0.78, 0.87] | +10.5 / -0.2 | +18.5 / -5.5 |
| Qwen3-32B AWQ, Phi-4-reasoning (thinking) | 0.97 [0.89, 1.05] | +11.7 / +16.7 | +8.3 / +3.7 |

Per model (Wald): Gemma 0.73 (p = 5e-10), Phi-4 0.82 (2e-5), Llama 0.87 (.005), Qwen2.5-72B 0.89 (.018),
Qwen3-32B 0.93 (.20), Phi-4-reasoning 1.01 (.82). Median output tokens, told best plan vs other: every model
writes fewer with the best plan (e.g. Qwen2.5-72B 662 vs 1,450; Qwen3-32B 4,016 vs 5,559).

Reading: non-reasoning models pay for the plan they execute (which explains their prompt-order effects); the
reasoning models' errors follow the data's M_min whatever plan they are told to follow.

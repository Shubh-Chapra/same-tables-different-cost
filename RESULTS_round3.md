# Round-3 outcomes (27 November 2026), against PREDICTIONS_round3.md

The predictions file is left as written on 26 November. Numbers below come from `results/pooled/summary.md`
(`python -m ijoin.pooled`), `results/bird/summary.md` (`python -m ijoin.bird_analyze`) and
`python -m ijoin.probe analyze --dir results/probe/<model>`.

| # | Prediction | Result | Verdict |
|---|---|---|---|
| 1 | New families: A-balanced OR < 1 | OR 0.87 (0.77-0.98, p = .028; pair resampling 0.77-0.975), Llama-3.3-70B + Gemma-3-27B | supported |
| 1 | (secondary) all open models | OR 0.87 (0.81-0.93, p = 8e-5), seven models | supported |
| 1 | B-swap gain, if anywhere, in non-reasoning step-by-step cells | Llama +14.7, Gemma +29.3 step by step (Holm p < .05); direct at floor | as expected |
| 2 | BIRD: OR(M_min) < 1 with input-size controls | 0.55 (0.48-0.64, p = 2e-17); below 1 in all 10 cells (0.39-0.70) | supported |
| 2 | (secondary) with M_surface | joint: M_min 0.56, M_surface 0.97 (n.s.) | M_min, not M_surface |
| 2 | (added 27 Nov, not pre-registered) within question | conditional logit over a question's two context DBs: 0.71 (0.49-0.94, p = .012, 1000 question resamples); joint M_min 0.67 (0.47-0.94), M_surface 1.09 (0.79-1.52) | supports |
| 2 | (added 27 Nov after the mock review, not pre-registered) near-miss control | near-miss rows = join rows failing exactly one condition (r = 0.08 with log M_min); M_min 0.56 across (p = 2e-16), 0.69 within (0.47-0.90, p = .004); near-miss itself 1.01 across, 0.78 within (p = .06) | M_min unchanged |
| 3 | SUM: OR(M_min) < 1 | 0.75 (0.66-0.85, p = 2e-5); joint M_min 0.78, M_surface 0.89 (p = .23) | supported |
| 3 | Star: OR(M_min) < 1 | 0.82 (0.72-0.92, p = 8e-4); joint M_min 0.81, M_surface 1.02 (p = .85) | supported |
| 5 | Shop 3,000 cap: B-swap gap between +20.0 and +7.3 | +12.0 (OR 0.81, p = .001) | supported |
| 5 | Shop 3,000 cap: A-balanced gap positive | +8.0 (OR 0.87, p = .04); mostly Qwen3 (+12.7 vs Phi-4-r +3.3) | supported |
| 5 | School: A-balanced OR < 1 at every cap | 0.81 / 0.73 / 0.78 at 2,000 / 3,000 / 4,000 (all p < .01) | supported |
| 5 | School B-swap at least as large under a cap | +14.3 / +12.3 / +8.3 vs +10.3 uncapped | partly (larger at 2,000-3,000, smaller at 4,000) |
| 6 | Validity: control near 0.5 | 0.81-0.996 above layer 0 (order IDs repeat across instances, so the bit is memorisable) | FAILED (design error in the check) |
| 6 | Validity: c, p decodable | 0.88-0.98 at best layer; layer 0 at 0.50 | holds |
| 6 | Primary: lower join-probe AUC on A-balanced high twin | 7B 0.959 vs 0.951 (p = .23); 14B 0.986 vs 0.982 (p = .13) | not supported (null) |

Not run: Mistral-Small-24B-Instruct-2501 (47 GB download exceeded the shared scratch quota twice, jobs 20692
and 20833). Probing models show no behavioural twin gap on the probing prompt (direct accuracy 8-13%), so the
probing null does not speak to models that do show the gap.

# Trace analysis (step-by-step responses)

1800 traces from 3 models. Plans are inferred from which order ids the trace writes down (heuristic; validate on a hand-labelled sample before publishing).

## Plan the model followed (% of traces)

|                                           |   customer-first |   full-scan |   mixed |   second-filter-first |   sparse |
|:------------------------------------------|-----------------:|------------:|--------:|----------------------:|---------:|
| ('Qwen/Qwen2.5-72B-Instruct-AWQ', 'high') |            41.00 |        8.00 |   28.00 |                  6.00 |    17.00 |
| ('Qwen/Qwen2.5-72B-Instruct-AWQ', 'low')  |            56.00 |        6.00 |   18.00 |                  2.00 |    19.00 |
| ('Qwen/Qwen3-32B', 'high')                |            15.00 |       63.00 |   21.00 |                  1.00 |     0.00 |
| ('Qwen/Qwen3-32B', 'low')                 |            21.00 |       70.00 |    9.00 |                  0.00 |     0.00 |
| ('microsoft/Phi-4-reasoning', 'high')     |            17.00 |       82.00 |    1.00 |                  0.00 |     0.00 |
| ('microsoft/Phi-4-reasoning', 'low')      |            18.00 |       81.00 |    1.00 |                  0.00 |     0.00 |

## Working set, first filter, accuracy (rows_written and size_S_C are medians)

| model                         |   ('accuracy', 'high') |   ('accuracy', 'low') |   ('rows_written', 'high') |   ('rows_written', 'low') |   ('size_S_C', 'high') |   ('size_S_C', 'low') |   ('filter1_exact', 'high') |   ('filter1_exact', 'low') |   ('recall_S_C', 'high') |   ('recall_S_C', 'low') |   ('invented_ids', 'high') |   ('invented_ids', 'low') |
|:------------------------------|-----------------------:|----------------------:|---------------------------:|--------------------------:|-----------------------:|----------------------:|----------------------------:|---------------------------:|-------------------------:|------------------------:|---------------------------:|--------------------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ |                   0.35 |                  0.34 |                      30.00 |                      9.00 |                  46.50 |                  8.00 |                        0.84 |                       0.82 |                     0.52 |                    0.64 |                       0.00 |                      0.00 |
| Qwen/Qwen3-32B                |                   0.85 |                  0.89 |                     116.50 |                    120.00 |                  46.50 |                  8.00 |                        0.29 |                       0.33 |                     0.92 |                    0.97 |                       0.03 |                      0.01 |
| microsoft/Phi-4-reasoning     |                   0.89 |                  0.95 |                     120.00 |                    120.00 |                  46.50 |                  8.00 |                        0.14 |                       0.17 |                     0.97 |                    0.97 |                       0.13 |                      0.05 |

## Accuracy by plan and twin

| plan                |   ('mean', 'high') |   ('mean', 'low') |   ('size', 'high') |   ('size', 'low') |
|:--------------------|-------------------:|------------------:|-------------------:|------------------:|
| customer-first      |               0.53 |              0.61 |             220.00 |            283.00 |
| full-scan           |               0.87 |              0.90 |             459.00 |            469.00 |
| mixed               |               0.53 |              0.45 |             149.00 |             83.00 |
| second-filter-first |               0.59 |              0.38 |              22.00 |              8.00 |
| sparse              |               0.42 |              0.32 |              50.00 |             57.00 |

## Customer-first traces: did the model write down the full intermediate?

recall_S_C = share of the target customers' orders the trace lists; recall_ans = share of answer rows listed.

| model                         |   ('n', 'high') |   ('n', 'low') |   ('accuracy', 'high') |   ('accuracy', 'low') |   ('recall_S_C', 'high') |   ('recall_S_C', 'low') |   ('recall_ans', 'high') |   ('recall_ans', 'low') |
|:------------------------------|----------------:|---------------:|-----------------------:|----------------------:|-------------------------:|------------------------:|-------------------------:|------------------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ |          124.00 |         167.00 |                   0.35 |                  0.40 |                     0.84 |                    0.86 |                     0.84 |                    0.90 |
| Qwen/Qwen3-32B                |           45.00 |          63.00 |                   0.78 |                  0.94 |                     0.84 |                    0.92 |                     0.88 |                    0.93 |
| microsoft/Phi-4-reasoning     |           51.00 |          53.00 |                   0.73 |                  0.91 |                     0.84 |                    0.88 |                     0.86 |                    0.87 |

## Does the working set explain the twin gap? (conditional logit, odds ratios)

- **twin only**: high: OR 0.78 (p = 0.057)
- **twin + rows written**: high: OR 0.74 (p = 0.035); log2_rows: OR 1.07 (p = 0.34)
- informative model-pair strata: 231

If the twin odds ratio moves toward 1 once rows written is added, the rows the model actually holds account for the gap; if it stays, near-miss rows (selectivity) remain a candidate.
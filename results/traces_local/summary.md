# Trace analysis (step-by-step responses)

1996 traces from 5 models. Plans are inferred from which order ids the trace writes down (heuristic; validate on a hand-labelled sample before publishing).

## Plan the model followed (% of traces)

|                                           |   customer-first |   full-scan |   mixed |   second-filter-first |   sparse |
|:------------------------------------------|-----------------:|------------:|--------:|----------------------:|---------:|
| ('Qwen/Qwen2.5-14B-Instruct', 'high')     |             9.00 |       40.00 |   38.00 |                  0.00 |    14.00 |
| ('Qwen/Qwen2.5-14B-Instruct', 'low')      |             4.00 |        2.00 |   12.00 |                  0.00 |    82.00 |
| ('Qwen/Qwen2.5-72B-Instruct-AWQ', 'high') |            64.00 |       13.00 |   18.00 |                  3.00 |     2.00 |
| ('Qwen/Qwen2.5-72B-Instruct-AWQ', 'low')  |            55.00 |        2.00 |    8.00 |                  5.00 |    30.00 |
| ('Qwen/Qwen3-32B', 'high')                |             9.00 |       71.00 |   20.00 |                  0.00 |     0.00 |
| ('Qwen/Qwen3-32B', 'low')                 |            18.00 |       60.00 |   22.00 |                  0.00 |     0.00 |
| ('microsoft/Phi-4-reasoning', 'high')     |            11.00 |       78.00 |   11.00 |                  0.00 |     0.00 |
| ('microsoft/Phi-4-reasoning', 'low')      |            12.00 |       86.00 |    1.00 |                  0.00 |     1.00 |
| ('microsoft/phi-4', 'high')               |            28.00 |       12.00 |   54.00 |                  4.00 |     2.00 |
| ('microsoft/phi-4', 'low')                |            22.00 |        4.00 |   21.00 |                 12.00 |    42.00 |

## Working set, first filter, accuracy (rows_written and size_S_C are medians)

| model                         |   ('accuracy', 'high') |   ('accuracy', 'low') |   ('rows_written', 'high') |   ('rows_written', 'low') |   ('size_S_C', 'high') |   ('size_S_C', 'low') |   ('filter1_exact', 'high') |   ('filter1_exact', 'low') |   ('recall_S_C', 'high') |   ('recall_S_C', 'low') |   ('invented_ids', 'high') |   ('invented_ids', 'low') |
|:------------------------------|-----------------------:|----------------------:|---------------------------:|--------------------------:|-----------------------:|----------------------:|----------------------------:|---------------------------:|-------------------------:|------------------------:|---------------------------:|--------------------------:|
| Qwen/Qwen2.5-14B-Instruct     |                   0.06 |                  0.12 |                      55.50 |                      1.00 |                  51.00 |                  6.00 |                        0.45 |                       0.45 |                     0.56 |                    0.20 |                       3.24 |                      0.00 |
| Qwen/Qwen2.5-72B-Instruct-AWQ |                   0.14 |                  0.45 |                      47.00 |                      5.00 |                  51.00 |                  6.00 |                        0.81 |                       0.86 |                     0.76 |                    0.62 |                       0.00 |                      0.01 |
| Qwen/Qwen3-32B                |                   0.77 |                  0.97 |                     120.00 |                    107.00 |                  51.00 |                  6.00 |                        0.27 |                       0.38 |                     0.97 |                    0.99 |                       0.03 |                      0.01 |
| microsoft/Phi-4-reasoning     |                   0.84 |                  0.93 |                     120.00 |                    120.00 |                  51.00 |                  6.00 |                        0.09 |                       0.17 |                     0.98 |                    0.98 |                       0.80 |                      0.01 |
| microsoft/phi-4               |                   0.31 |                  0.39 |                      35.00 |                      4.00 |                  51.00 |                  6.00 |                        0.68 |                       0.86 |                     0.52 |                    0.45 |                       0.17 |                      0.01 |

## Accuracy by plan and twin

| plan                |   ('mean', 'high') |   ('mean', 'low') |   ('size', 'high') |   ('size', 'low') |
|:--------------------|-------------------:|------------------:|-------------------:|------------------:|
| customer-first      |               0.27 |              0.63 |             242.00 |            219.00 |
| full-scan           |               0.61 |              0.93 |             425.00 |            309.00 |
| mixed               |               0.33 |              0.57 |             281.00 |            127.00 |
| second-filter-first |               0.14 |              0.55 |              14.00 |             33.00 |
| sparse              |               0.12 |              0.19 |              34.00 |            312.00 |

## Customer-first traces: did the model write down the full intermediate?

recall_S_C = share of the target customers' orders the trace lists; recall_ans = share of answer rows listed.

| model                         |   ('n', 'high') |   ('n', 'low') |   ('accuracy', 'high') |   ('accuracy', 'low') |   ('recall_S_C', 'high') |   ('recall_S_C', 'low') |   ('recall_ans', 'high') |   ('recall_ans', 'low') |
|:------------------------------|----------------:|---------------:|-----------------------:|----------------------:|-------------------------:|------------------------:|-------------------------:|------------------------:|
| Qwen/Qwen2.5-14B-Instruct     |           18.00 |           7.00 |                   0.00 |                  0.29 |                     0.72 |                    0.69 |                     0.68 |                    0.61 |
| Qwen/Qwen2.5-72B-Instruct-AWQ |          128.00 |         110.00 |                   0.19 |                  0.54 |                     0.87 |                    0.82 |                     0.80 |                    0.92 |
| Qwen/Qwen3-32B                |           17.00 |          36.00 |                   0.76 |                  0.94 |                     0.85 |                    0.97 |                     0.91 |                    0.98 |
| microsoft/Phi-4-reasoning     |           22.00 |          23.00 |                   0.45 |                  0.83 |                     0.85 |                    0.90 |                     0.92 |                    0.86 |
| microsoft/phi-4               |           57.00 |          43.00 |                   0.32 |                  0.53 |                     0.83 |                    0.74 |                     0.68 |                    0.83 |

## Does the working set explain the twin gap? (conditional logit, odds ratios)

- **twin only**: high: OR 0.33 (p = 4.3e-16)
- **twin + rows written**: high: OR 0.25 (p = 2e-09); log2_rows: OR 1.13 (p = 0.11)
- informative model-pair strata: 292

If the twin odds ratio moves toward 1 once rows written is added, the rows the model actually holds account for the gap; if it stays, near-miss rows (selectivity) remain a candidate.
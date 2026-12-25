# Results

**Decision: n/a** - the GO rule applies to the main Type A pilot with full prompts; this run is a control or another pair family.

## Paired accuracy (low-M twin vs high-M twin)
Gap = acc_low - acc_high in percentage points, 95% bootstrap CI over pairs. low_only / high_only = discordant pairs. Holm correction within pair type. `split` breaks A-balanced pairs down by which side was the selective one in the low twin.

| model                     | mode   | pair_type   | split           |   pairs |   acc_low |   acc_high |   gap_pts |   ci_lo |   ci_hi |   low_only |   high_only |   mcnemar_p |   holm_p | passes   |
|:--------------------------|:-------|:------------|:----------------|--------:|----------:|-----------:|----------:|--------:|--------:|-----------:|------------:|------------:|---------:|:---------|
| Qwen/Qwen3-32B-AWQ        | b2000  | A-balanced  | all             |     150 |      49.3 |       40   |      9.33 |  -1.33  |   19.3  |         39 |          25 |    0.103    |   0.769  | False    |
| Qwen/Qwen3-32B-AWQ        | b2000  | A-balanced  | small=customers |      78 |      66.7 |       41   |     25.6  |  11.5   |   38.5  |         27 |           7 |    0.000821 |   0.0148 | True     |
| Qwen/Qwen3-32B-AWQ        | b2000  | A-balanced  | small=products  |      72 |      30.6 |       38.9 |     -8.33 | -22.2   |    6.94 |         12 |          18 |    0.362    |   1      | False    |
| Qwen/Qwen3-32B-AWQ        | b2000  | B-swap      | all             |     150 |      56.7 |       41.3 |     15.3  |   5.33  |   26    |         44 |          21 |    0.00592  |   0.0355 | True     |
| Qwen/Qwen3-32B-AWQ        | b3000  | A-balanced  | all             |     150 |      74.7 |       56.7 |     18    |   8     |   28    |         45 |          18 |    0.000898 |   0.0153 | True     |
| Qwen/Qwen3-32B-AWQ        | b3000  | A-balanced  | small=customers |      78 |      80.8 |       56.4 |     24.4  |  10.3   |   37.2  |         26 |           7 |    0.00132  |   0.0211 | True     |
| Qwen/Qwen3-32B-AWQ        | b3000  | A-balanced  | small=products  |      72 |      68.1 |       56.9 |     11.1  |  -2.78  |   25    |         19 |          11 |    0.2      |   1      | False    |
| Qwen/Qwen3-32B-AWQ        | b3000  | B-swap      | all             |     150 |      73.3 |       60   |     13.3  |   3.33  |   22.7  |         38 |          18 |    0.0105   |   0.0523 | False    |
| Qwen/Qwen3-32B-AWQ        | b4000  | A-balanced  | all             |     150 |      76.7 |       65.3 |     11.3  |   0.667 |   21.3  |         40 |          23 |    0.043    |   0.455  | False    |
| Qwen/Qwen3-32B-AWQ        | b4000  | A-balanced  | small=customers |      78 |      80.8 |       66.7 |     14.1  |   0     |   28.2  |         21 |          10 |    0.0708   |   0.637  | False    |
| Qwen/Qwen3-32B-AWQ        | b4000  | A-balanced  | small=products  |      72 |      72.2 |       63.9 |      8.33 |  -6.94  |   23.6  |         19 |          13 |    0.377    |   1      | False    |
| Qwen/Qwen3-32B-AWQ        | b4000  | B-swap      | all             |     150 |      82.7 |       70.7 |     12    |   2.67  |   21.3  |         36 |          18 |    0.0198   |   0.0793 | False    |
| microsoft/Phi-4-reasoning | b2000  | A-balanced  | all             |     150 |      52   |       37.3 |     14.7  |   4     |   25.3  |         46 |          24 |    0.0115   |   0.173  | False    |
| microsoft/Phi-4-reasoning | b2000  | A-balanced  | small=customers |      78 |      59   |       38.5 |     20.5  |   5.13  |   35.9  |         29 |          13 |    0.0195   |   0.273  | False    |
| microsoft/Phi-4-reasoning | b2000  | A-balanced  | small=products  |      72 |      44.4 |       36.1 |      8.33 |  -5.56  |   22.2  |         17 |          11 |    0.345    |   1      | False    |
| microsoft/Phi-4-reasoning | b2000  | B-swap      | all             |     150 |      56.7 |       43.3 |     13.3  |   2     |   24.7  |         48 |          28 |    0.0286   |   0.081  | False    |
| microsoft/Phi-4-reasoning | b3000  | A-balanced  | all             |     150 |      82   |       74   |      8    |  -0.667 |   16.7  |         28 |          16 |    0.0961   |   0.769  | False    |
| microsoft/Phi-4-reasoning | b3000  | A-balanced  | small=customers |      78 |      89.7 |       76.9 |     12.8  |   2.56  |   24.4  |         15 |           5 |    0.0414   |   0.455  | False    |
| microsoft/Phi-4-reasoning | b3000  | A-balanced  | small=products  |      72 |      73.6 |       70.8 |      2.78 |  -9.72  |   16.7  |         13 |          11 |    0.839    |   1      | False    |
| microsoft/Phi-4-reasoning | b3000  | B-swap      | all             |     150 |      82.7 |       71.3 |     11.3  |   2     |   20.7  |         35 |          18 |    0.027    |   0.081  | False    |
| microsoft/Phi-4-reasoning | b4000  | A-balanced  | all             |     150 |      88.7 |       78   |     10.7  |   2     |   19.3  |         31 |          15 |    0.0259   |   0.337  | False    |
| microsoft/Phi-4-reasoning | b4000  | A-balanced  | small=customers |      78 |      91   |       76.9 |     14.1  |   3.85  |   25.6  |         16 |           5 |    0.0266   |   0.337  | False    |
| microsoft/Phi-4-reasoning | b4000  | A-balanced  | small=products  |      72 |      86.1 |       79.2 |      6.94 |  -6.94  |   20.8  |         15 |          10 |    0.424    |   1      | False    |
| microsoft/Phi-4-reasoning | b4000  | B-swap      | all             |     150 |      88   |       83.3 |      4.67 |  -3.33  |   12.7  |         23 |          16 |    0.337    |   0.337  | False    |

![paired accuracy](paired_accuracy.png)

## Within-pair effect (conditional logit, all cells pooled)

- **A-balanced** (per doubling of M_min): odds ratio **0.78** (95% CI 0.71-0.85, p = 1.6e-08, 350 informative pair-cells); resampling whole pairs: 95% CI 0.71-0.85, p = 0.001 (1000 resamples)
- **B-swap** (per doubling of M_surface): odds ratio **0.81** (95% CI 0.75-0.87, p = 2.4e-08, 343 informative pair-cells); resampling whole pairs: 95% CI 0.74-0.88, p = 0.001 (1000 resamples)

## Accuracy against a constant guess

A model that reads the data should beat the best constant guess; the most common answer shows whether it mostly repeats one number.

| cell                              |   n |   accuracy_pct |   constant_guess_pct |   most_common_answer |   its_share_pct |
|:----------------------------------|----:|---------------:|---------------------:|---------------------:|----------------:|
| Qwen/Qwen3-32B-AWQ | b2000        | 600 |           46.8 |                 25.3 |                    3 |            27.7 |
| Qwen/Qwen3-32B-AWQ | b3000        | 600 |           66.2 |                 25.3 |                    3 |            27.3 |
| Qwen/Qwen3-32B-AWQ | b4000        | 600 |           73.8 |                 25.3 |                    3 |            28.6 |
| microsoft/Phi-4-reasoning | b2000 | 600 |           47.3 |                 25.3 |                    2 |            33.7 |
| microsoft/Phi-4-reasoning | b3000 | 600 |           77.5 |                 25.3 |                    2 |            28.3 |
| microsoft/Phi-4-reasoning | b4000 | 600 |           84.5 |                 25.3 |                    2 |            26.2 |

## Effort and output health

| model                     | mode   | pair_type   | split           |   out_tok_low |   out_tok_high |   unparsed_pct |   truncated_pct |
|:--------------------------|:-------|:------------|:----------------|--------------:|---------------:|---------------:|----------------:|
| Qwen/Qwen3-32B-AWQ        | b2000  | A-balanced  | all             |      1.98e+03 |       1.99e+03 |          0     |            95   |
| Qwen/Qwen3-32B-AWQ        | b2000  | A-balanced  | small=customers |      1.96e+03 |       1.98e+03 |          0     |            91.7 |
| Qwen/Qwen3-32B-AWQ        | b2000  | A-balanced  | small=products  |      2e+03    |       2e+03    |          0     |            98.6 |
| Qwen/Qwen3-32B-AWQ        | b2000  | B-swap      | all             |      1.94e+03 |       2e+03    |          0     |            93   |
| Qwen/Qwen3-32B-AWQ        | b3000  | A-balanced  | all             |      2.91e+03 |       2.91e+03 |          0     |            86.3 |
| Qwen/Qwen3-32B-AWQ        | b3000  | A-balanced  | small=customers |      2.86e+03 |       2.89e+03 |          0     |            82.1 |
| Qwen/Qwen3-32B-AWQ        | b3000  | A-balanced  | small=products  |      2.97e+03 |       2.94e+03 |          0     |            91   |
| Qwen/Qwen3-32B-AWQ        | b3000  | B-swap      | all             |      2.73e+03 |       2.94e+03 |          0     |            79.7 |
| Qwen/Qwen3-32B-AWQ        | b4000  | A-balanced  | all             |      3.58e+03 |       3.77e+03 |          0     |            70.3 |
| Qwen/Qwen3-32B-AWQ        | b4000  | A-balanced  | small=customers |      3.43e+03 |       3.76e+03 |          0     |            68.6 |
| Qwen/Qwen3-32B-AWQ        | b4000  | A-balanced  | small=products  |      3.75e+03 |       3.77e+03 |          0     |            72.2 |
| Qwen/Qwen3-32B-AWQ        | b4000  | B-swap      | all             |      3.28e+03 |       3.64e+03 |          0.667 |            56.3 |
| microsoft/Phi-4-reasoning | b2000  | A-balanced  | all             |      2e+03    |       2.01e+03 |          0     |            98.3 |
| microsoft/Phi-4-reasoning | b2000  | A-balanced  | small=customers |      1.98e+03 |       2.01e+03 |          0     |            96.8 |
| microsoft/Phi-4-reasoning | b2000  | A-balanced  | small=products  |      2.01e+03 |       2.01e+03 |          0     |           100   |
| microsoft/Phi-4-reasoning | b2000  | B-swap      | all             |      2e+03    |       2.01e+03 |          0     |            95.3 |
| microsoft/Phi-4-reasoning | b3000  | A-balanced  | all             |      2.88e+03 |       2.98e+03 |          0     |            85.7 |
| microsoft/Phi-4-reasoning | b3000  | A-balanced  | small=customers |      2.76e+03 |       2.96e+03 |          0     |            75.6 |
| microsoft/Phi-4-reasoning | b3000  | A-balanced  | small=products  |      3.01e+03 |       2.99e+03 |          0     |            96.5 |
| microsoft/Phi-4-reasoning | b3000  | B-swap      | all             |      2.74e+03 |       2.98e+03 |          0     |            76.7 |
| microsoft/Phi-4-reasoning | b4000  | A-balanced  | all             |      3.49e+03 |       3.71e+03 |          0     |            52.7 |
| microsoft/Phi-4-reasoning | b4000  | A-balanced  | small=customers |      3.22e+03 |       3.66e+03 |          0     |            44.9 |
| microsoft/Phi-4-reasoning | b4000  | A-balanced  | small=products  |      3.79e+03 |       3.76e+03 |          0     |            61.1 |
| microsoft/Phi-4-reasoning | b4000  | B-swap      | all             |      3.17e+03 |       3.79e+03 |          0     |            44.3 |

## Accuracy by query template (%)

| cell                              | pair_type   | template       |   high |   low |
|:----------------------------------|:------------|:---------------|-------:|------:|
| Qwen/Qwen3-32B-AWQ | b2000        | A-balanced  | count_distinct |   58.5 |  73.2 |
| Qwen/Qwen3-32B-AWQ | b2000        | A-balanced  | count_rows     |   33   |  40.4 |
| Qwen/Qwen3-32B-AWQ | b2000        | B-swap      | count_distinct |   51.8 |  76.8 |
| Qwen/Qwen3-32B-AWQ | b2000        | B-swap      | count_rows     |   35.1 |  44.7 |
| Qwen/Qwen3-32B-AWQ | b3000        | A-balanced  | count_distinct |   70.7 |  92.7 |
| Qwen/Qwen3-32B-AWQ | b3000        | A-balanced  | count_rows     |   51.4 |  67.9 |
| Qwen/Qwen3-32B-AWQ | b3000        | B-swap      | count_distinct |   67.9 |  80.4 |
| Qwen/Qwen3-32B-AWQ | b3000        | B-swap      | count_rows     |   55.3 |  69.1 |
| Qwen/Qwen3-32B-AWQ | b4000        | A-balanced  | count_distinct |   80.5 |  92.7 |
| Qwen/Qwen3-32B-AWQ | b4000        | A-balanced  | count_rows     |   59.6 |  70.6 |
| Qwen/Qwen3-32B-AWQ | b4000        | B-swap      | count_distinct |   78.6 |  80.4 |
| Qwen/Qwen3-32B-AWQ | b4000        | B-swap      | count_rows     |   66   |  84   |
| microsoft/Phi-4-reasoning | b2000 | A-balanced  | count_distinct |   56.1 |  80.5 |
| microsoft/Phi-4-reasoning | b2000 | A-balanced  | count_rows     |   30.3 |  41.3 |
| microsoft/Phi-4-reasoning | b2000 | B-swap      | count_distinct |   51.8 |  73.2 |
| microsoft/Phi-4-reasoning | b2000 | B-swap      | count_rows     |   38.3 |  46.8 |
| microsoft/Phi-4-reasoning | b3000 | A-balanced  | count_distinct |   78   |  87.8 |
| microsoft/Phi-4-reasoning | b3000 | A-balanced  | count_rows     |   72.5 |  79.8 |
| microsoft/Phi-4-reasoning | b3000 | B-swap      | count_distinct |   66.1 |  87.5 |
| microsoft/Phi-4-reasoning | b3000 | B-swap      | count_rows     |   74.5 |  79.8 |
| microsoft/Phi-4-reasoning | b4000 | A-balanced  | count_distinct |   92.7 |  82.9 |
| microsoft/Phi-4-reasoning | b4000 | A-balanced  | count_rows     |   72.5 |  90.8 |
| microsoft/Phi-4-reasoning | b4000 | B-swap      | count_distinct |   85.7 |  94.6 |
| microsoft/Phi-4-reasoning | b4000 | B-swap      | count_rows     |   81.9 |  84   |

## What wrong answers look like
Share of wrong answers equal to a shortcut (drop_city / drop_second_filter = one filter ignored; rows_not_distinct = counted rows instead of customers); over_pct = answer too large.

| cell                              | twin   |   wrong |   over_pct |   =all_city_customers_pct |   =drop_city_pct |   =drop_second_filter_pct |   =rows_not_distinct_pct |
|:----------------------------------|:-------|--------:|-----------:|--------------------------:|-----------------:|--------------------------:|-------------------------:|
| Qwen/Qwen3-32B-AWQ | b2000        | high   |     178 |       60.1 |                      2.25 |             1.69 |                      2.25 |                     7.3  |
| Qwen/Qwen3-32B-AWQ | b2000        | low    |     141 |       64.5 |                      3.55 |             4.26 |                      4.26 |                     5.67 |
| Qwen/Qwen3-32B-AWQ | b3000        | high   |     125 |       60.8 |                      0.8  |             3.2  |                      0.8  |                     5.6  |
| Qwen/Qwen3-32B-AWQ | b3000        | low    |      78 |       65.4 |                      3.85 |             0    |                      5.13 |                     5.13 |
| Qwen/Qwen3-32B-AWQ | b4000        | high   |      95 |       62.1 |                      2.11 |             0    |                      2.11 |                     5.26 |
| Qwen/Qwen3-32B-AWQ | b4000        | low    |      60 |       66.7 |                      6.67 |             0    |                      6.67 |                     3.33 |
| microsoft/Phi-4-reasoning | b2000 | high   |     179 |       22.9 |                      1.68 |             0    |                      1.68 |                     3.91 |
| microsoft/Phi-4-reasoning | b2000 | low    |     137 |       16.1 |                      2.92 |             0    |                      3.65 |                     2.92 |
| microsoft/Phi-4-reasoning | b3000 | high   |      82 |       32.9 |                      1.22 |             0    |                      1.22 |                     6.1  |
| microsoft/Phi-4-reasoning | b3000 | low    |      53 |       28.3 |                      3.77 |             3.77 |                      3.77 |                     3.77 |
| microsoft/Phi-4-reasoning | b4000 | high   |      58 |       55.2 |                      0    |             1.72 |                      0    |                     1.72 |
| microsoft/Phi-4-reasoning | b4000 | low    |      35 |       31.4 |                      0    |             0    |                      0    |                     2.86 |

## Warnings

- Qwen/Qwen3-32B-AWQ | b2000 | A-balanced: 95% truncated - raise max_tokens
- Qwen/Qwen3-32B-AWQ | b2000 | B-swap: 93% truncated - raise max_tokens
- Qwen/Qwen3-32B-AWQ | b3000 | A-balanced: 86% truncated - raise max_tokens
- Qwen/Qwen3-32B-AWQ | b3000 | B-swap: 80% truncated - raise max_tokens
- Qwen/Qwen3-32B-AWQ | b4000 | A-balanced: 70% truncated - raise max_tokens
- Qwen/Qwen3-32B-AWQ | b4000 | B-swap: 56% truncated - raise max_tokens
- microsoft/Phi-4-reasoning | b2000 | A-balanced: 98% truncated - raise max_tokens
- microsoft/Phi-4-reasoning | b2000 | B-swap: 95% truncated - raise max_tokens
- microsoft/Phi-4-reasoning | b3000 | A-balanced: 86% truncated - raise max_tokens
- microsoft/Phi-4-reasoning | b3000 | B-swap: 77% truncated - raise max_tokens
- microsoft/Phi-4-reasoning | b4000 | A-balanced: 53% truncated - raise max_tokens
- microsoft/Phi-4-reasoning | b4000 | B-swap: 44% truncated - raise max_tokens
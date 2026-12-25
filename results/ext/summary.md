# Results

**Decision: n/a** - the GO rule applies to the main Type A pilot with full prompts; this run is a control or another pair family.

## Paired accuracy (low-M twin vs high-M twin)
Gap = acc_low - acc_high in percentage points, 95% bootstrap CI over pairs. low_only / high_only = discordant pairs. Holm correction within pair type. `split` breaks A-balanced pairs down by which side was the selective one in the low twin.

| model                         | mode   | pair_type   | split           |   pairs |   acc_low |   acc_high |   gap_pts |   ci_lo |   ci_hi |   low_only |   high_only |   mcnemar_p |   holm_p | passes   |
|:------------------------------|:-------|:------------|:----------------|--------:|----------:|-----------:|----------:|--------:|--------:|-----------:|------------:|------------:|---------:|:---------|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | all             |     300 |    22     |      13    |     9     |   2.67  |  15     |         60 |          33 |    0.0067   | 0.0924   | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | small=customers |     128 |    30.5   |      12.5  |    18     |   7.03  |  28.1   |         37 |          14 |    0.00177  | 0.0283   | True     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | small=products  |     172 |    15.7   |      13.4  |     2.33  |  -4.65  |   9.88  |         23 |          19 |    0.644    | 1        | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | all             |     300 |     6     |       9    |    -3     |  -6.67  |   0.667 |         12 |          21 |    0.163    | 1        | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | small=customers |     128 |     1.56  |       6.25 |    -4.69  |  -9.38  |  -0.781 |          1 |           7 |    0.0703   | 0.773    | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | small=products  |     172 |     9.3   |      11    |    -1.74  |  -7.56  |   4.07  |         11 |          14 |    0.69     | 1        | False    |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | all             |     300 |    83     |      67.3  |    15.7   |   9     |  22.3   |         77 |          30 |    6.28e-06 | 0.000113 | True     |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | small=customers |     128 |    84.4   |      67.2  |    17.2   |   7.03  |  27.3   |         35 |          13 |    0.00209  | 0.0313   | True     |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | small=products  |     172 |    82     |      67.4  |    14.5   |   6.4   |  22.7   |         42 |          17 |    0.00155  | 0.0263   | True     |
| Qwen/Qwen3-32B-AWQ            | direct | A-balanced  | all             |     300 |     2.67  |       1.33 |     1.33  |  -1     |   3.67  |          8 |           4 |    0.388    | 1        | False    |
| Qwen/Qwen3-32B-AWQ            | direct | A-balanced  | small=customers |     128 |     0.781 |       0    |     0.781 |   0     |   2.34  |          1 |           0 |    1        | 1        | False    |
| Qwen/Qwen3-32B-AWQ            | direct | A-balanced  | small=products  |     172 |     4.07  |       2.33 |     1.74  |  -1.74  |   5.81  |          7 |           4 |    0.549    | 1        | False    |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | all             |     300 |    94     |      87.3  |     6.67  |   2     |  11     |         35 |          15 |    0.0066   | 0.0924   | False    |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | small=customers |     128 |    96.1   |      88.3  |     7.81  |   1.56  |  14.8   |         15 |           5 |    0.0414   | 0.497    | False    |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | small=products  |     172 |    92.4   |      86.6  |     5.81  |  -0.581 |  12.2   |         20 |          10 |    0.0987   | 0.987    | False    |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | all             |     300 |    90.3   |      86    |     4.33  |  -0.333 |   9.33  |         35 |          22 |    0.111    | 0.992    | False    |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | small=customers |     128 |    90.6   |      88.3  |     2.34  |  -5.47  |  10.2   |         14 |          11 |    0.69     | 1        | False    |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | small=products  |     172 |    90.1   |      84.3  |     5.81  |  -0.581 |  12.2   |         21 |          11 |    0.11     | 0.992    | False    |

![paired accuracy](paired_accuracy.png)

## Within-pair effect (conditional logit, all cells pooled)

- **A-balanced** (per doubling of M_min): odds ratio **0.78** (95% CI 0.72-0.86, p = 6.4e-08, 352 informative pair-cells); resampling whole pairs: 95% CI 0.71-0.86, p = 0.001 (1000 resamples)

## Accuracy against a constant guess

A model that reads the data should beat the best constant guess; the most common answer shows whether it mostly repeats one number.

| cell                                   |   n |   accuracy_pct |   constant_guess_pct |   most_common_answer |   its_share_pct |
|:---------------------------------------|----:|---------------:|---------------------:|---------------------:|----------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | 600 |           17.5 |                 14.7 |                    4 |            8.15 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | 600 |            7.5 |                 14.7 |                   14 |           21.3  |
| Qwen/Qwen3-32B-AWQ | cot               | 600 |           75.2 |                 14.7 |                    3 |           14.8  |
| Qwen/Qwen3-32B-AWQ | direct            | 600 |            2   |                 14.7 |                   15 |           16.8  |
| microsoft/Phi-4-reasoning | cot        | 600 |           90.7 |                 14.7 |                    2 |           14.5  |
| microsoft/Phi-4-reasoning | direct     | 600 |           88.2 |                 14.7 |                    2 |           14.4  |

## Effort and output health

| model                         | mode   | pair_type   | split           |   out_tok_low |   out_tok_high |   unparsed_pct |   truncated_pct |
|:------------------------------|:-------|:------------|:----------------|--------------:|---------------:|---------------:|----------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | all             |      1.44e+03 |       1.48e+03 |          1.83  |           1.83  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | small=customers |    759        |       1.45e+03 |          1.17  |           1.17  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | small=products  |      1.94e+03 |       1.5e+03  |          2.33  |           2.33  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | all             |      6.69     |       6.74     |          0     |           0     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | small=customers |      6.91     |       6.79     |          0     |           0     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | small=products  |      6.52     |       6.7      |          0     |           0     |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | all             |      6.03e+03 |       6.9e+03  |          1.83  |           1.67  |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | small=customers |      5.67e+03 |       6.92e+03 |          2.34  |           2.34  |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | small=products  |      6.3e+03  |       6.89e+03 |          1.45  |           1.16  |
| Qwen/Qwen3-32B-AWQ            | direct | A-balanced  | all             |      6.93     |       7.07     |          0     |           0     |
| Qwen/Qwen3-32B-AWQ            | direct | A-balanced  | small=customers |      7.29     |       7.1      |          0     |           0     |
| Qwen/Qwen3-32B-AWQ            | direct | A-balanced  | small=products  |      6.67     |       7.05     |          0     |           0     |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | all             |      5.69e+03 |       6.34e+03 |          0.333 |           0.667 |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | small=customers |      4.84e+03 |       6.41e+03 |          0     |           0.391 |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | small=products  |      6.31e+03 |       6.29e+03 |          0.581 |           0.872 |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | all             |      4.57e+03 |       5e+03    |          1.83  |           2.67  |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | small=customers |      4.02e+03 |       5.03e+03 |          1.95  |           2.34  |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | small=products  |      4.98e+03 |       4.98e+03 |          1.74  |           2.91  |

## Accuracy by query template (%)

| cell                                   | pair_type   | template   |   high |   low |
|:---------------------------------------|:------------|:-----------|-------:|------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | count_rows | 15.3   | 18.7  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | sum_qty    | 10.7   | 25.3  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | count_rows | 14     |  8.67 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | sum_qty    |  4     |  3.33 |
| Qwen/Qwen3-32B-AWQ | cot               | A-balanced  | count_rows | 64     | 86.7  |
| Qwen/Qwen3-32B-AWQ | cot               | A-balanced  | sum_qty    | 70.7   | 79.3  |
| Qwen/Qwen3-32B-AWQ | direct            | A-balanced  | count_rows |  2     |  4    |
| Qwen/Qwen3-32B-AWQ | direct            | A-balanced  | sum_qty    |  0.667 |  1.33 |
| microsoft/Phi-4-reasoning | cot        | A-balanced  | count_rows | 86     | 91.3  |
| microsoft/Phi-4-reasoning | cot        | A-balanced  | sum_qty    | 88.7   | 96.7  |
| microsoft/Phi-4-reasoning | direct     | A-balanced  | count_rows | 86.7   | 90    |
| microsoft/Phi-4-reasoning | direct     | A-balanced  | sum_qty    | 85.3   | 90.7  |

## What wrong answers look like
Share of wrong answers equal to a shortcut (drop_city / drop_second_filter = one filter ignored; rows_not_distinct = counted rows instead of customers); over_pct = answer too large.

| cell                                   | twin   |   wrong |   over_pct |   =count_not_sum_pct |   =drop_city_pct |   =drop_region_pct |   =drop_second_filter_pct |
|:---------------------------------------|:-------|--------:|-----------:|---------------------:|-----------------:|-------------------:|--------------------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | high   |     254 |       87.8 |                0     |            0.394 |              9.06  |                     0.394 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | low    |     230 |       75.2 |                0.435 |            5.65  |             11.7   |                     4.78  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | high   |     273 |       85.3 |                0     |            0.366 |              3.3   |                     0.733 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | low    |     282 |       78   |                0     |            7.09  |              6.38  |                     1.42  |
| Qwen/Qwen3-32B-AWQ | cot               | high   |      91 |       76.9 |                0     |            0     |             33     |                     0     |
| Qwen/Qwen3-32B-AWQ | cot               | low    |      47 |       53.2 |                4.26  |            0     |              6.38  |                     6.38  |
| Qwen/Qwen3-32B-AWQ | direct            | high   |     296 |       95.3 |                0     |            1.01  |              0.676 |                     0.338 |
| Qwen/Qwen3-32B-AWQ | direct            | low    |     292 |       86.6 |                0.342 |            2.05  |              3.08  |                     1.03  |
| microsoft/Phi-4-reasoning | cot        | high   |      37 |       64.9 |                0     |            0     |             24.3   |                     0     |
| microsoft/Phi-4-reasoning | cot        | low    |      17 |       52.9 |                0     |           11.8   |             11.8   |                     5.88  |
| microsoft/Phi-4-reasoning | direct     | high   |      34 |       70.6 |                2.94  |            0     |             14.7   |                     0     |
| microsoft/Phi-4-reasoning | direct     | low    |      26 |       19.2 |                3.85  |            0     |              3.85  |                     0     |

## Warnings

- Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced: floor (both twins < 20%) - uninformative
- Qwen/Qwen3-32B-AWQ | direct | A-balanced: floor (both twins < 20%) - uninformative
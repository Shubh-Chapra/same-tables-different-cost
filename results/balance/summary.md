# Results

**Decision: n/a** - the GO rule applies to the main Type A pilot with full prompts; this run is a control or another pair family.

## Paired accuracy (low-M twin vs high-M twin)
Gap = acc_low - acc_high in percentage points, 95% bootstrap CI over pairs. low_only / high_only = discordant pairs. Holm correction within pair type. `split` breaks A-balanced pairs down by which side was the selective one in the low twin.

| model                         | mode   | pair_type   | split           |   pairs |   acc_low |   acc_high |   gap_pts |   ci_lo |   ci_hi |   low_only |   high_only |   mcnemar_p |   holm_p | passes   |
|:------------------------------|:-------|:------------|:----------------|--------:|----------:|-----------:|----------:|--------:|--------:|-----------:|------------:|------------:|---------:|:---------|
| Qwen/Qwen2.5-14B-Instruct     | cot    | A-balanced  | all             |     150 |     13.3  |      12.7  |     0.667 |  -6.67  |   8     |         16 |          15 |    1        | 1        | False    |
| Qwen/Qwen2.5-14B-Instruct     | cot    | A-balanced  | small=customers |      72 |     16.7  |      18.1  |    -1.39  | -13.9   |  11.1   |         10 |          11 |    1        | 1        | False    |
| Qwen/Qwen2.5-14B-Instruct     | cot    | A-balanced  | small=products  |      78 |     10.3  |       7.69 |     2.56  |  -5.13  |  10.3   |          6 |           4 |    0.754    | 1        | False    |
| Qwen/Qwen2.5-14B-Instruct     | cot    | B-swap      | all             |     150 |     21.3  |      12    |     9.33  |   1.33  |  17.3   |         27 |          13 |    0.0385   | 0.346    | False    |
| Qwen/Qwen2.5-14B-Instruct     | direct | A-balanced  | all             |     150 |     12.7  |      12.7  |     0     |  -6.67  |   7.33  |         15 |          15 |    1        | 1        | False    |
| Qwen/Qwen2.5-14B-Instruct     | direct | A-balanced  | small=customers |      72 |     12.5  |      12.5  |     0     |  -9.72  |   9.72  |          7 |           7 |    1        | 1        | False    |
| Qwen/Qwen2.5-14B-Instruct     | direct | A-balanced  | small=products  |      78 |     12.8  |      12.8  |     0     | -10.3   |  10.3   |          8 |           8 |    1        | 1        | False    |
| Qwen/Qwen2.5-14B-Instruct     | direct | B-swap      | all             |     150 |     12.7  |      16.7  |    -4     | -11.3   |   3.33  |         12 |          18 |    0.362    | 1        | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | all             |     150 |     27.3  |      30.7  |    -3.33  | -12.7   |   6.67  |         25 |          30 |    0.59     | 1        | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | small=customers |      72 |     36.1  |      37.5  |    -1.39  | -16.7   |  13.9   |         16 |          17 |    1        | 1        | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | small=products  |      78 |     19.2  |      24.4  |    -5.13  | -16.7   |   6.41  |          9 |          13 |    0.523    | 1        | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | B-swap      | all             |     150 |     41.3  |      40    |     1.33  |  -9.33  |  11.3   |         33 |          31 |    0.901    | 1        | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | all             |     150 |     23.3  |      12    |    11.3   |   5.33  |  18     |         21 |           4 |    0.000911 | 0.0291   | True     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | small=customers |      72 |     11.1  |       6.94 |     4.17  |  -4.17  |  12.5   |          6 |           3 |    0.508    | 1        | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | small=products  |      78 |     34.6  |      16.7  |    17.9   |   8.97  |  28.2   |         15 |           1 |    0.000519 | 0.0171   | True     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | B-swap      | all             |     150 |     12.7  |      28    |   -15.3   | -22     |  -8.67  |          3 |          26 |    1.52e-05 | 0.000168 | False    |
| Qwen/Qwen3-32B                | cot    | A-balanced  | all             |     150 |     91.3  |      80.7  |    10.7   |   2.67  |  18     |         26 |          10 |    0.0113   | 0.351    | False    |
| Qwen/Qwen3-32B                | cot    | A-balanced  | small=customers |      72 |     95.8  |      86.1  |     9.72  |   0     |  19.4   |         10 |           3 |    0.0923   | 1        | False    |
| Qwen/Qwen3-32B                | cot    | A-balanced  | small=products  |      78 |     87.2  |      75.6  |    11.5   |   0     |  23.1   |         16 |           7 |    0.0931   | 1        | False    |
| Qwen/Qwen3-32B                | cot    | B-swap      | all             |     150 |     87.3  |      88.7  |    -1.33  |  -8.67  |   6     |         16 |          18 |    0.864    | 1        | False    |
| Qwen/Qwen3-32B                | direct | A-balanced  | all             |     150 |      7.33 |       5.33 |     2     |  -3.33  |   7.33  |          9 |           6 |    0.607    | 1        | False    |
| Qwen/Qwen3-32B                | direct | A-balanced  | small=customers |      72 |      4.17 |       6.94 |    -2.78  |  -9.72  |   4.17  |          2 |           4 |    0.688    | 1        | False    |
| Qwen/Qwen3-32B                | direct | A-balanced  | small=products  |      78 |     10.3  |       3.85 |     6.41  |  -1.28  |  14.1   |          7 |           2 |    0.18     | 1        | False    |
| Qwen/Qwen3-32B                | direct | B-swap      | all             |     150 |      7.33 |      12    |    -4.67  | -10.7   |   0.667 |          6 |          13 |    0.167    | 1        | False    |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | all             |     150 |     79.3  |      68.7  |    10.7   |   1.33  |  20     |         34 |          18 |    0.0365   | 1        | False    |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | small=customers |      72 |     84.7  |      73.6  |    11.1   |  -1.39  |  23.6   |         16 |           8 |    0.152    | 1        | False    |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | small=products  |      78 |     74.4  |      64.1  |    10.3   |  -2.56  |  23.1   |         18 |          10 |    0.185    | 1        | False    |
| Qwen/Qwen3-32B-AWQ            | cot    | B-swap      | all             |     150 |     82    |      86.7  |    -4.67  | -12.7   |   3.33  |         14 |          21 |    0.311    | 1        | False    |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | all             |     150 |     94.7  |      88    |     6.67  |   0.667 |  12.7   |         15 |           5 |    0.0414   | 1        | False    |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | small=customers |      72 |     95.8  |      88.9  |     6.94  |   0     |  15.3   |          7 |           2 |    0.18     | 1        | False    |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | small=products  |      78 |     93.6  |      87.2  |     6.41  |  -1.28  |  15.4   |          8 |           3 |    0.227    | 1        | False    |
| microsoft/Phi-4-reasoning     | cot    | B-swap      | all             |     150 |     95.3  |      90    |     5.33  |  -0.667 |  11.3   |         15 |           7 |    0.134    | 0.937    | False    |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | all             |     150 |     90.7  |      86    |     4.67  |  -2     |  12     |         18 |          11 |    0.265    | 1        | False    |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | small=customers |      72 |     91.7  |      87.5  |     4.17  |  -5.56  |  15.3   |          9 |           6 |    0.607    | 1        | False    |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | small=products  |      78 |     89.7  |      84.6  |     5.13  |  -3.85  |  14.1   |          9 |           5 |    0.424    | 1        | False    |
| microsoft/Phi-4-reasoning     | direct | B-swap      | all             |     150 |     90.7  |      89.3  |     1.33  |  -5.33  |   8     |         14 |          12 |    0.845    | 1        | False    |
| microsoft/phi-4               | cot    | A-balanced  | all             |     150 |     38.7  |      34.7  |     4     |  -6.67  |  14.7   |         37 |          31 |    0.545    | 1        | False    |
| microsoft/phi-4               | cot    | A-balanced  | small=customers |      72 |     43.1  |      34.7  |     8.33  |  -8.33  |  23.6   |         21 |          15 |    0.405    | 1        | False    |
| microsoft/phi-4               | cot    | A-balanced  | small=products  |      78 |     34.6  |      34.6  |     0     | -14.1   |  14.1   |         16 |          16 |    1        | 1        | False    |
| microsoft/phi-4               | cot    | B-swap      | all             |     150 |     52.7  |      34    |    18.7   |   9.33  |  28.7   |         44 |          16 |    0.000394 | 0.00394  | True     |
| microsoft/phi-4               | direct | A-balanced  | all             |     150 |     15.3  |      10.7  |     4.67  |  -2     |  11.3   |         18 |          11 |    0.265    | 1        | False    |
| microsoft/phi-4               | direct | A-balanced  | small=customers |      72 |     13.9  |      13.9  |     0     |  -9.72  |   9.72  |          6 |           6 |    1        | 1        | False    |
| microsoft/phi-4               | direct | A-balanced  | small=products  |      78 |     16.7  |       7.69 |     8.97  |  -1.28  |  19.2   |         12 |           5 |    0.143    | 1        | False    |
| microsoft/phi-4               | direct | B-swap      | all             |     150 |     22.7  |      14.7  |     8     |  -0.667 |  16.7   |         29 |          17 |    0.104    | 0.83     | False    |

![paired accuracy](paired_accuracy.png)

## Within-pair effect (conditional logit, all cells pooled)

- **A-balanced** (per doubling of M_min): odds ratio **0.85** (95% CI 0.78-0.92, p = 6.2e-05, 390 informative pair-cells); resampling whole pairs: 95% CI 0.78-0.93, p = 0.001 (1000 resamples)
- **B-swap** (per doubling of M_surface): odds ratio **0.97** (95% CI 0.91-1.03, p = 0.34, 405 informative pair-cells); resampling whole pairs: 95% CI 0.90-1.04, p = 0.41 (1000 resamples)

## Accuracy against a constant guess

A model that reads the data should beat the best constant guess; the most common answer shows whether it mostly repeats one number.

| cell                                   |   n |   accuracy_pct |   constant_guess_pct |   most_common_answer |   its_share_pct |
|:---------------------------------------|----:|---------------:|---------------------:|---------------------:|----------------:|
| Qwen/Qwen2.5-14B-Instruct | cot        | 600 |           14.8 |                 25.3 |                    1 |            26.7 |
| Qwen/Qwen2.5-14B-Instruct | direct     | 600 |           13.7 |                 25.3 |                   12 |            33.2 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | 600 |           34.8 |                 25.3 |                    2 |            25.9 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | 600 |           19   |                 25.3 |                    3 |            48.2 |
| Qwen/Qwen3-32B | cot                   | 600 |           87   |                 25.3 |                    3 |            27.4 |
| Qwen/Qwen3-32B | direct                | 600 |            8   |                 25.3 |                    3 |            17   |
| Qwen/Qwen3-32B-AWQ | cot               | 600 |           79.2 |                 25.3 |                    2 |            26   |
| microsoft/Phi-4-reasoning | cot        | 600 |           92   |                 25.3 |                    3 |            26.4 |
| microsoft/Phi-4-reasoning | direct     | 600 |           89.2 |                 25.3 |                    2 |            27.1 |
| microsoft/phi-4 | cot                  | 600 |           40   |                 25.3 |                    1 |            30.9 |
| microsoft/phi-4 | direct               | 600 |           15.8 |                 25.3 |                    0 |            23.8 |

## Effort and output health

| model                         | mode   | pair_type   | split           |   out_tok_low |   out_tok_high |   unparsed_pct |   truncated_pct |
|:------------------------------|:-------|:------------|:----------------|--------------:|---------------:|---------------:|----------------:|
| Qwen/Qwen2.5-14B-Instruct     | cot    | A-balanced  | all             |    845        |       1.21e+03 |          2.67  |           2.67  |
| Qwen/Qwen2.5-14B-Instruct     | cot    | A-balanced  | small=customers |    630        |       1.12e+03 |          1.39  |           1.39  |
| Qwen/Qwen2.5-14B-Instruct     | cot    | A-balanced  | small=products  |      1.04e+03 |       1.3e+03  |          3.85  |           3.85  |
| Qwen/Qwen2.5-14B-Instruct     | cot    | B-swap      | all             |    576        |       1.07e+03 |          2.33  |           2.33  |
| Qwen/Qwen2.5-14B-Instruct     | direct | A-balanced  | all             |      6.57     |       6.61     |          0     |           0     |
| Qwen/Qwen2.5-14B-Instruct     | direct | A-balanced  | small=customers |      6.65     |       6.57     |          0     |           0     |
| Qwen/Qwen2.5-14B-Instruct     | direct | A-balanced  | small=products  |      6.5      |       6.65     |          0     |           0     |
| Qwen/Qwen2.5-14B-Instruct     | direct | B-swap      | all             |      6.51     |       6.35     |          0     |           0     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | all             |    883        |       1.01e+03 |          0.333 |           0.333 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | small=customers |    633        |     986        |          0.694 |           0.694 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | small=products  |      1.11e+03 |       1.03e+03 |          0     |           0     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | B-swap      | all             |    694        |       1.23e+03 |          1.33  |           1.33  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | all             |      6.28     |       6.36     |          0     |           0     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | small=customers |      6.54     |       6.29     |          0     |           0     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | small=products  |      6.04     |       6.42     |          0     |           0     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | B-swap      | all             |      6.34     |       6.03     |          0     |           0     |
| Qwen/Qwen3-32B                | cot    | A-balanced  | all             |      5.19e+03 |       5.97e+03 |          0.333 |           0.333 |
| Qwen/Qwen3-32B                | cot    | A-balanced  | small=customers |      4.74e+03 |       5.99e+03 |          0.694 |           0.694 |
| Qwen/Qwen3-32B                | cot    | A-balanced  | small=products  |      5.6e+03  |       5.96e+03 |          0     |           0     |
| Qwen/Qwen3-32B                | cot    | B-swap      | all             |      4.34e+03 |       4.99e+03 |          0     |           0     |
| Qwen/Qwen3-32B                | direct | A-balanced  | all             |      6.59     |       6.69     |          0     |           0     |
| Qwen/Qwen3-32B                | direct | A-balanced  | small=customers |      6.69     |       6.6      |          0     |           0     |
| Qwen/Qwen3-32B                | direct | A-balanced  | small=products  |      6.49     |       6.78     |          0     |           0     |
| Qwen/Qwen3-32B                | direct | B-swap      | all             |      6.57     |       6.35     |          0     |           0     |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | all             |      5.27e+03 |       5.51e+03 |          2.33  |           2     |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | small=customers |      4.8e+03  |       5.54e+03 |          2.08  |           2.08  |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | small=products  |      5.71e+03 |       5.48e+03 |          2.56  |           1.92  |
| Qwen/Qwen3-32B-AWQ            | cot    | B-swap      | all             |      4.8e+03  |       4.97e+03 |          3     |           3     |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | all             |      4.72e+03 |       5.17e+03 |          0.333 |           0.333 |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | small=customers |      4.47e+03 |       4.84e+03 |          0     |           0     |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | small=products  |      4.96e+03 |       5.48e+03 |          0.641 |           0.641 |
| microsoft/Phi-4-reasoning     | cot    | B-swap      | all             |      4.13e+03 |       4.69e+03 |          0     |           0     |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | all             |      3.57e+03 |       3.98e+03 |          0.333 |           0.667 |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | small=customers |      3.1e+03  |       3.86e+03 |          0.694 |           0.694 |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | small=products  |      4.01e+03 |       4.08e+03 |          0     |           0.641 |
| microsoft/Phi-4-reasoning     | direct | B-swap      | all             |      3.06e+03 |       3.86e+03 |          0.667 |           0.667 |
| microsoft/phi-4               | cot    | A-balanced  | all             |    814        |     991        |          1.33  |           1.33  |
| microsoft/phi-4               | cot    | A-balanced  | small=customers |    751        |       1.07e+03 |          2.08  |           2.08  |
| microsoft/phi-4               | cot    | A-balanced  | small=products  |    872        |     917        |          0.641 |           0.641 |
| microsoft/phi-4               | cot    | B-swap      | all             |    674        |     693        |          0.333 |           0.333 |
| microsoft/phi-4               | direct | A-balanced  | all             |      6        |       6        |          0     |           0     |
| microsoft/phi-4               | direct | A-balanced  | small=customers |      6        |       6        |          0     |           0     |
| microsoft/phi-4               | direct | A-balanced  | small=products  |      6        |       6        |          0     |           0     |
| microsoft/phi-4               | direct | B-swap      | all             |      6        |       6        |          0     |           0     |

## Accuracy by query template (%)

| cell                                   | pair_type   | template       |   high |   low |
|:---------------------------------------|:------------|:---------------|-------:|------:|
| Qwen/Qwen2.5-14B-Instruct | cot        | A-balanced  | count_distinct |  22.9  | 20    |
| Qwen/Qwen2.5-14B-Instruct | cot        | A-balanced  | count_rows     |   9.57 | 11.3  |
| Qwen/Qwen2.5-14B-Instruct | cot        | B-swap      | count_distinct |  13.3  | 36.7  |
| Qwen/Qwen2.5-14B-Instruct | cot        | B-swap      | count_rows     |  11.1  | 11.1  |
| Qwen/Qwen2.5-14B-Instruct | direct     | A-balanced  | count_distinct |  34.3  | 28.6  |
| Qwen/Qwen2.5-14B-Instruct | direct     | A-balanced  | count_rows     |   6.09 |  7.83 |
| Qwen/Qwen2.5-14B-Instruct | direct     | B-swap      | count_distinct |  30    | 25    |
| Qwen/Qwen2.5-14B-Instruct | direct     | B-swap      | count_rows     |   7.78 |  4.44 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | count_distinct |  45.7  | 42.9  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | count_rows     |  26.1  | 22.6  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | B-swap      | count_distinct |  65    | 55    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | B-swap      | count_rows     |  23.3  | 32.2  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | count_distinct |  25.7  | 37.1  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | count_rows     |   7.83 | 19.1  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | B-swap      | count_distinct |  31.7  | 15    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | B-swap      | count_rows     |  25.6  | 11.1  |
| Qwen/Qwen3-32B | cot                   | A-balanced  | count_distinct |  88.6  | 97.1  |
| Qwen/Qwen3-32B | cot                   | A-balanced  | count_rows     |  78.3  | 89.6  |
| Qwen/Qwen3-32B | cot                   | B-swap      | count_distinct |  88.3  | 91.7  |
| Qwen/Qwen3-32B | cot                   | B-swap      | count_rows     |  88.9  | 84.4  |
| Qwen/Qwen3-32B | direct                | A-balanced  | count_distinct |  20    | 17.1  |
| Qwen/Qwen3-32B | direct                | A-balanced  | count_rows     |   0.87 |  4.35 |
| Qwen/Qwen3-32B | direct                | B-swap      | count_distinct |  21.7  | 18.3  |
| Qwen/Qwen3-32B | direct                | B-swap      | count_rows     |   5.56 |  0    |
| Qwen/Qwen3-32B-AWQ | cot               | A-balanced  | count_distinct |  91.4  | 88.6  |
| Qwen/Qwen3-32B-AWQ | cot               | A-balanced  | count_rows     |  61.7  | 76.5  |
| Qwen/Qwen3-32B-AWQ | cot               | B-swap      | count_distinct |  93.3  | 90    |
| Qwen/Qwen3-32B-AWQ | cot               | B-swap      | count_rows     |  82.2  | 76.7  |
| microsoft/Phi-4-reasoning | cot        | A-balanced  | count_distinct |  80    | 97.1  |
| microsoft/Phi-4-reasoning | cot        | A-balanced  | count_rows     |  90.4  | 93.9  |
| microsoft/Phi-4-reasoning | cot        | B-swap      | count_distinct |  91.7  | 93.3  |
| microsoft/Phi-4-reasoning | cot        | B-swap      | count_rows     |  88.9  | 96.7  |
| microsoft/Phi-4-reasoning | direct     | A-balanced  | count_distinct |  85.7  | 85.7  |
| microsoft/Phi-4-reasoning | direct     | A-balanced  | count_rows     |  86.1  | 92.2  |
| microsoft/Phi-4-reasoning | direct     | B-swap      | count_distinct |  88.3  | 95    |
| microsoft/Phi-4-reasoning | direct     | B-swap      | count_rows     |  90    | 87.8  |
| microsoft/phi-4 | cot                  | A-balanced  | count_distinct |  40    | 51.4  |
| microsoft/phi-4 | cot                  | A-balanced  | count_rows     |  33    | 34.8  |
| microsoft/phi-4 | cot                  | B-swap      | count_distinct |  43.3  | 66.7  |
| microsoft/phi-4 | cot                  | B-swap      | count_rows     |  27.8  | 43.3  |
| microsoft/phi-4 | direct               | A-balanced  | count_distinct |  34.3  | 28.6  |
| microsoft/phi-4 | direct               | A-balanced  | count_rows     |   3.48 | 11.3  |
| microsoft/phi-4 | direct               | B-swap      | count_distinct |  28.3  | 38.3  |
| microsoft/phi-4 | direct               | B-swap      | count_rows     |   5.56 | 12.2  |

## What wrong answers look like
Share of wrong answers equal to a shortcut (drop_city / drop_second_filter = one filter ignored; rows_not_distinct = counted rows instead of customers); over_pct = answer too large.

| cell                                   | twin   |   wrong |   over_pct |   =all_city_customers_pct |   =drop_city_pct |   =drop_second_filter_pct |   =rows_not_distinct_pct |
|:---------------------------------------|:-------|--------:|-----------:|--------------------------:|-----------------:|--------------------------:|-------------------------:|
| Qwen/Qwen2.5-14B-Instruct | cot        | high   |     250 |       40.4 |                     2.4   |            0.4   |                     2.4   |                     2.8  |
| Qwen/Qwen2.5-14B-Instruct | cot        | low    |     246 |       26.8 |                     0.813 |            0.407 |                     0.813 |                     1.63 |
| Qwen/Qwen2.5-14B-Instruct | direct     | high   |     256 |       86.7 |                     3.52  |            0.781 |                     3.52  |                     8.98 |
| Qwen/Qwen2.5-14B-Instruct | direct     | low    |     262 |       91.2 |                     5.73  |            0.382 |                     6.11  |                     7.63 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | high   |     191 |       70.2 |                     3.66  |            1.57  |                     3.66  |                     4.71 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | low    |     195 |       71.3 |                     3.08  |            1.03  |                     6.15  |                     6.15 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | high   |     240 |       83.3 |                     7.08  |            2.92  |                     7.08  |                     9.58 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | low    |     246 |       87.8 |                    18.3   |            0.813 |                    18.7   |                    11    |
| Qwen/Qwen3-32B | cot                   | high   |      45 |       60   |                     0     |            0     |                     0     |                     2.22 |
| Qwen/Qwen3-32B | cot                   | low    |      32 |       59.4 |                     0     |            0     |                     0     |                    12.5  |
| Qwen/Qwen3-32B | direct                | high   |     274 |       91.2 |                    11.7   |            2.55  |                    12     |                     9.12 |
| Qwen/Qwen3-32B | direct                | low    |     278 |       95   |                    14.4   |            0.719 |                    14.7   |                    12.6  |
| Qwen/Qwen3-32B-AWQ | cot               | high   |      64 |       71.9 |                     0     |            0     |                     0     |                     0    |
| Qwen/Qwen3-32B-AWQ | cot               | low    |      45 |       75.6 |                     4.44  |            2.22  |                     8.89  |                     4.44 |
| microsoft/Phi-4-reasoning | cot        | high   |      32 |       46.9 |                     3.12  |            3.12  |                     3.12  |                     9.38 |
| microsoft/Phi-4-reasoning | cot        | low    |      15 |       53.3 |                     6.67  |            0     |                     6.67  |                    20    |
| microsoft/Phi-4-reasoning | direct     | high   |      35 |       28.6 |                     0     |            0     |                     0     |                     0    |
| microsoft/Phi-4-reasoning | direct     | low    |      27 |       40.7 |                     0     |            0     |                     0     |                     3.7  |
| microsoft/phi-4 | cot                  | high   |     192 |       31.8 |                     3.12  |            0.521 |                     3.12  |                     3.12 |
| microsoft/phi-4 | cot                  | low    |     163 |       23.9 |                     1.84  |            0     |                     2.45  |                     2.45 |
| microsoft/phi-4 | direct               | high   |     262 |       32.8 |                     0     |            0     |                     0     |                     1.53 |
| microsoft/phi-4 | direct               | low    |     243 |       53.5 |                     0     |            1.23  |                     1.23  |                     3.7  |

## Warnings

- Qwen/Qwen2.5-14B-Instruct | cot | A-balanced: floor (both twins < 20%) - uninformative
- Qwen/Qwen2.5-14B-Instruct | direct | A-balanced: floor (both twins < 20%) - uninformative
- Qwen/Qwen2.5-14B-Instruct | direct | B-swap: floor (both twins < 20%) - uninformative
- Qwen/Qwen3-32B | direct | A-balanced: floor (both twins < 20%) - uninformative
- Qwen/Qwen3-32B | direct | B-swap: floor (both twins < 20%) - uninformative
- microsoft/phi-4 | direct | A-balanced: floor (both twins < 20%) - uninformative
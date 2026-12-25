# Results

**Decision: n/a** - the GO rule applies to the main Type A pilot with full prompts; this run is a control or another pair family.

## Paired accuracy (low-M twin vs high-M twin)
Gap = acc_low - acc_high in percentage points, 95% bootstrap CI over pairs. low_only / high_only = discordant pairs. Holm correction within pair type. `split` breaks A-balanced pairs down by which side was the selective one in the low twin.

| model                         | mode   | pair_type   | split           |   pairs |   acc_low |   acc_high |   gap_pts |   ci_lo |   ci_hi |   low_only |   high_only |   mcnemar_p |   holm_p | passes   |
|:------------------------------|:-------|:------------|:----------------|--------:|----------:|-----------:|----------:|--------:|--------:|-----------:|------------:|------------:|---------:|:---------|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | all             |     150 |      28   |      24.7  |      3.33 |  -6.67  |   13.3  |         32 |          27 |    0.603    |  1       | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | small=customers |      78 |      21.8 |      29.5  |     -7.69 | -21.8   |    6.41 |         12 |          18 |    0.362    |  1       | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | small=products  |      72 |      34.7 |      19.4  |     15.3  |   1.39  |   29.2  |         20 |           9 |    0.0614   |  0.688   | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | B-swap      | all             |     150 |      33.3 |      27.3  |      6    |  -4     |   16    |         36 |          27 |    0.314    |  0.314   | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | all             |     150 |      14.7 |      13.3  |      1.33 |  -6     |    8.67 |         16 |          14 |    0.856    |  1       | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | small=customers |      78 |      12.8 |      16.7  |     -3.85 | -12.8   |    5.13 |          5 |           8 |    0.581    |  1       | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | small=products  |      72 |      16.7 |       9.72 |      6.94 |  -4.17  |   18.1  |         11 |           6 |    0.332    |  1       | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | B-swap      | all             |     150 |      10   |      22    |    -12    | -18.7   |   -5.33 |          6 |          24 |    0.00143  |  0.00715 | False    |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | all             |     150 |      88   |      72    |     16    |   7.33  |   24.7  |         35 |          11 |    0.000536 |  0.00803 | True     |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | small=customers |      78 |      91   |      71.8  |     19.2  |   7.69  |   30.8  |         20 |           5 |    0.00408  |  0.0571  | True     |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | small=products  |      72 |      84.7 |      72.2  |     12.5  |   0     |   25    |         15 |           6 |    0.0784   |  0.784   | False    |
| Qwen/Qwen3-32B-AWQ            | cot    | B-swap      | all             |     150 |      88   |      79.3  |      8.67 |   0.667 |   16.7  |         26 |          13 |    0.0533   |  0.16    | False    |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | all             |     150 |      92   |      82.7  |      9.33 |   2     |   16.7  |         24 |          10 |    0.0243   |  0.316   | False    |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | small=customers |      78 |      94.9 |      84.6  |     10.3  |   1.28  |   19.2  |         11 |           3 |    0.0574   |  0.688   | False    |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | small=products  |      72 |      88.9 |      80.6  |      8.33 |  -4.17  |   20.8  |         13 |           7 |    0.263    |  1       | False    |
| microsoft/Phi-4-reasoning     | cot    | B-swap      | all             |     150 |      90   |      78    |     12    |   4.67  |   20    |         27 |           9 |    0.00393  |  0.0157  | True     |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | all             |     150 |      85.3 |      81.3  |      4    |  -4     |   12    |         22 |          16 |    0.418    |  1       | False    |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | small=customers |      78 |      85.9 |      80.8  |      5.13 |  -5.13  |   15.4  |         11 |           7 |    0.481    |  1       | False    |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | small=products  |      72 |      84.7 |      81.9  |      2.78 |  -9.72  |   15.3  |         11 |           9 |    0.824    |  1       | False    |
| microsoft/Phi-4-reasoning     | direct | B-swap      | all             |     150 |      86.7 |      78.7  |      8    |   0     |   16.7  |         27 |          15 |    0.0884   |  0.177   | False    |

![paired accuracy](paired_accuracy.png)

## Within-pair effect (conditional logit, all cells pooled)

- **A-balanced** (per doubling of M_min): odds ratio **0.82** (95% CI 0.73-0.91, p = 0.00036, 207 informative pair-cells); resampling whole pairs: 95% CI 0.72-0.92, p = 0.001 (1000 resamples)
- **B-swap** (per doubling of M_surface): odds ratio **0.89** (95% CI 0.82-0.98, p = 0.019, 210 informative pair-cells); resampling whole pairs: 95% CI 0.82-0.97, p = 0.012 (1000 resamples)

## Accuracy against a constant guess

A model that reads the data should beat the best constant guess; the most common answer shows whether it mostly repeats one number.

| cell                                   |   n |   accuracy_pct |   constant_guess_pct |   most_common_answer |   its_share_pct |
|:---------------------------------------|----:|---------------:|---------------------:|---------------------:|----------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | 600 |           28.3 |                 25.3 |                    3 |            23.8 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | 600 |           15   |                 25.3 |                    4 |            42.7 |
| Qwen/Qwen3-32B-AWQ | cot               | 600 |           81.8 |                 25.3 |                    2 |            26.1 |
| microsoft/Phi-4-reasoning | cot        | 600 |           85.7 |                 25.3 |                    2 |            26.5 |
| microsoft/Phi-4-reasoning | direct     | 600 |           83   |                 25.3 |                    2 |            26.3 |

## Effort and output health

| model                         | mode   | pair_type   | split           |   out_tok_low |   out_tok_high |   unparsed_pct |   truncated_pct |
|:------------------------------|:-------|:------------|:----------------|--------------:|---------------:|---------------:|----------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | all             |      1.04e+03 |       1.2e+03  |          2.33  |           2.33  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | small=customers |    799        |       1.08e+03 |          1.28  |           1.28  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | small=products  |      1.31e+03 |       1.34e+03 |          3.47  |           3.47  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | B-swap      | all             |    622        |       1.13e+03 |          1.33  |           1.33  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | all             |      6.25     |       6.27     |          0     |           0     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | small=customers |      6.49     |       6.26     |          0     |           0     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | small=products  |      6        |       6.28     |          0     |           0     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | B-swap      | all             |      6.31     |       6        |          0     |           0     |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | all             |      4.97e+03 |       5.45e+03 |          1     |           1     |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | small=customers |      4.7e+03  |       5.44e+03 |          0.641 |           0.641 |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | small=products  |      5.26e+03 |       5.46e+03 |          1.39  |           1.39  |
| Qwen/Qwen3-32B-AWQ            | cot    | B-swap      | all             |      4.37e+03 |       4.65e+03 |          0.667 |           0.667 |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | all             |      4.22e+03 |       4.29e+03 |          0.667 |           0.667 |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | small=customers |      3.43e+03 |       4.35e+03 |          0     |           0     |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | small=products  |      5.08e+03 |       4.23e+03 |          1.39  |           1.39  |
| microsoft/Phi-4-reasoning     | cot    | B-swap      | all             |      3.4e+03  |       5.19e+03 |          2     |           2     |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | all             |      2.99e+03 |       3.29e+03 |          0.667 |           0.667 |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | small=customers |      2.33e+03 |       3.41e+03 |          0     |           0     |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | small=products  |      3.72e+03 |       3.17e+03 |          1.39  |           1.39  |
| microsoft/Phi-4-reasoning     | direct | B-swap      | all             |      2.45e+03 |       3.58e+03 |          1.67  |           1.67  |

## Accuracy by query template (%)

| cell                                   | pair_type   | template       |   high |   low |
|:---------------------------------------|:------------|:---------------|-------:|------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | count_distinct |  43.9  | 41.5  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | count_rows     |  17.4  | 22.9  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | B-swap      | count_distinct |  33.9  | 39.3  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | B-swap      | count_rows     |  23.4  | 29.8  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | count_distinct |   4.88 | 14.6  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | count_rows     |  16.5  | 14.7  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | B-swap      | count_distinct |  17.9  |  3.57 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | B-swap      | count_rows     |  24.5  | 13.8  |
| Qwen/Qwen3-32B-AWQ | cot               | A-balanced  | count_distinct |  92.7  | 97.6  |
| Qwen/Qwen3-32B-AWQ | cot               | A-balanced  | count_rows     |  64.2  | 84.4  |
| Qwen/Qwen3-32B-AWQ | cot               | B-swap      | count_distinct |  85.7  | 89.3  |
| Qwen/Qwen3-32B-AWQ | cot               | B-swap      | count_rows     |  75.5  | 87.2  |
| microsoft/Phi-4-reasoning | cot        | A-balanced  | count_distinct |  82.9  | 92.7  |
| microsoft/Phi-4-reasoning | cot        | A-balanced  | count_rows     |  82.6  | 91.7  |
| microsoft/Phi-4-reasoning | cot        | B-swap      | count_distinct |  71.4  | 89.3  |
| microsoft/Phi-4-reasoning | cot        | B-swap      | count_rows     |  81.9  | 90.4  |
| microsoft/Phi-4-reasoning | direct     | A-balanced  | count_distinct |  85.4  | 95.1  |
| microsoft/Phi-4-reasoning | direct     | A-balanced  | count_rows     |  79.8  | 81.7  |
| microsoft/Phi-4-reasoning | direct     | B-swap      | count_distinct |  76.8  | 83.9  |
| microsoft/Phi-4-reasoning | direct     | B-swap      | count_rows     |  79.8  | 88.3  |

## What wrong answers look like
Share of wrong answers equal to a shortcut (drop_city / drop_second_filter = one filter ignored; rows_not_distinct = counted rows instead of customers); over_pct = answer too large.

| cell                                   | twin   |   wrong |   over_pct |   =all_city_customers_pct |   =drop_city_pct |   =drop_second_filter_pct |   =rows_not_distinct_pct |
|:---------------------------------------|:-------|--------:|-----------:|--------------------------:|-----------------:|--------------------------:|-------------------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | high   |     215 |       76.3 |                      7.91 |             4.19 |                      7.91 |                     7.91 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | low    |     204 |       83.8 |                      8.82 |             1.47 |                     12.3  |                     7.84 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | high   |     247 |       87.4 |                     19.4  |             2.83 |                     19.4  |                    10.5  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | low    |     263 |       91.6 |                     22.8  |             2.66 |                     24.3  |                     9.51 |
| Qwen/Qwen3-32B-AWQ | cot               | high   |      71 |       70.4 |                      2.82 |             0    |                      2.82 |                     2.82 |
| Qwen/Qwen3-32B-AWQ | cot               | low    |      33 |       69.7 |                     15.2  |             3.03 |                     15.2  |                     3.03 |
| microsoft/Phi-4-reasoning | cot        | high   |      53 |       54.7 |                      0    |             0    |                      0    |                    11.3  |
| microsoft/Phi-4-reasoning | cot        | low    |      25 |       32   |                      4    |             0    |                      4    |                     4    |
| microsoft/Phi-4-reasoning | direct     | high   |      55 |       54.5 |                      1.82 |             0    |                      1.82 |                     1.82 |
| microsoft/Phi-4-reasoning | direct     | low    |      40 |       37.5 |                      0    |             0    |                      0    |                    10    |

## Warnings

- Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced: floor (both twins < 20%) - uninformative
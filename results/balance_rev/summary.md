# Results

**Decision: n/a** - the GO rule applies to the main Type A pilot with full prompts; this run is a control or another pair family.

## Paired accuracy (low-M twin vs high-M twin)
Gap = acc_low - acc_high in percentage points, 95% bootstrap CI over pairs. low_only / high_only = discordant pairs. Holm correction within pair type. `split` breaks A-balanced pairs down by which side was the selective one in the low twin.

| model                         | mode   | pair_type   | split   |   pairs |   acc_low |   acc_high |   gap_pts |   ci_lo |   ci_hi |   low_only |   high_only |   mcnemar_p |   holm_p | passes   |
|:------------------------------|:-------|:------------|:--------|--------:|----------:|-----------:|----------:|--------:|--------:|-----------:|------------:|------------:|---------:|:---------|
| Qwen/Qwen2.5-14B-Instruct     | cot    | B-swap-rev  | all     |     150 |      18.7 |       22   |     -3.33 |   -11.3 |    4.67 |         17 |          22 |      0.522  |    1     | False    |
| Qwen/Qwen2.5-14B-Instruct     | direct | B-swap-rev  | all     |     150 |      13.3 |       16.7 |     -3.33 |   -10   |    3.33 |         11 |          16 |      0.442  |    1     | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | B-swap-rev  | all     |     150 |      24   |       26.7 |     -2.67 |   -12.7 |    7.33 |         27 |          31 |      0.694  |    1     | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | B-swap-rev  | all     |     150 |      16   |       20.7 |     -4.67 |   -12   |    2.67 |         12 |          19 |      0.281  |    1     | False    |
| Qwen/Qwen3-32B-AWQ            | cot    | B-swap-rev  | all     |     150 |      76.7 |       84   |     -7.33 |   -16   |    1.33 |         18 |          29 |      0.144  |    1     | False    |
| microsoft/Phi-4-reasoning     | cot    | B-swap-rev  | all     |     150 |      90.7 |       88   |      2.67 |    -4   |    9.33 |         15 |          11 |      0.557  |    1     | False    |
| microsoft/Phi-4-reasoning     | direct | B-swap-rev  | all     |     150 |      86.7 |       89.3 |     -2.67 |   -10   |    4.67 |         14 |          18 |      0.597  |    1     | False    |
| microsoft/phi-4               | cot    | B-swap-rev  | all     |     150 |      25.3 |       39.3 |    -14    |   -24   |   -3.33 |         23 |          44 |      0.0139 |    0.125 | False    |
| microsoft/phi-4               | direct | B-swap-rev  | all     |     150 |      18   |       21.3 |     -3.33 |   -11.3 |    4.67 |         16 |          21 |      0.511  |    1     | False    |

![paired accuracy](paired_accuracy.png)

## Within-pair effect (conditional logit, all cells pooled)

- **B-swap-rev** (per doubling of M_surface): odds ratio **0.89** (95% CI 0.83-0.96, p = 0.0016, 364 informative pair-cells); resampling whole pairs: 95% CI 0.82-0.95, p = 0.001 (1000 resamples)

## Accuracy against a constant guess

A model that reads the data should beat the best constant guess; the most common answer shows whether it mostly repeats one number.

| cell                                   |   n |   accuracy_pct |   constant_guess_pct |   most_common_answer |   its_share_pct |
|:---------------------------------------|----:|---------------:|---------------------:|---------------------:|----------------:|
| Qwen/Qwen2.5-14B-Instruct | cot        | 300 |           20.3 |                 25.3 |                    1 |            35.7 |
| Qwen/Qwen2.5-14B-Instruct | direct     | 300 |           15   |                 25.3 |                    3 |            23.7 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | 300 |           25.3 |                 25.3 |                    2 |            22   |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | 300 |           18.3 |                 25.3 |                    3 |            51   |
| Qwen/Qwen3-32B-AWQ | cot               | 300 |           80.3 |                 25.3 |                    2 |            27   |
| microsoft/Phi-4-reasoning | cot        | 300 |           89.3 |                 25.3 |                    2 |            27.9 |
| microsoft/Phi-4-reasoning | direct     | 300 |           88   |                 25.3 |                    1 |            26.9 |
| microsoft/phi-4 | cot                  | 300 |           32.3 |                 25.3 |                    1 |            25.9 |
| microsoft/phi-4 | direct               | 300 |           19.7 |                 25.3 |                    2 |            26.7 |

## Effort and output health

| model                         | mode   | pair_type   | split   |   out_tok_low |   out_tok_high |   unparsed_pct |   truncated_pct |
|:------------------------------|:-------|:------------|:--------|--------------:|---------------:|---------------:|----------------:|
| Qwen/Qwen2.5-14B-Instruct     | cot    | B-swap-rev  | all     |      1.21e+03 |       1.11e+03 |          4.67  |           4.67  |
| Qwen/Qwen2.5-14B-Instruct     | direct | B-swap-rev  | all     |      6.45     |       6.46     |          0     |           0     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | B-swap-rev  | all     |    793        |       1.13e+03 |          1.33  |           1.33  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | B-swap-rev  | all     |      6.23     |       6.35     |          0     |           0     |
| Qwen/Qwen3-32B-AWQ            | cot    | B-swap-rev  | all     |      6e+03    |       5.41e+03 |          3.67  |           3     |
| microsoft/Phi-4-reasoning     | cot    | B-swap-rev  | all     |      5.47e+03 |       4.35e+03 |          0.667 |           0.667 |
| microsoft/Phi-4-reasoning     | direct | B-swap-rev  | all     |      4.26e+03 |       3.34e+03 |          1     |           1.33  |
| microsoft/phi-4               | cot    | B-swap-rev  | all     |    891        |     622        |          1     |           1     |
| microsoft/phi-4               | direct | B-swap-rev  | all     |      6        |       6        |          0     |           0     |

## Accuracy by query template (%)

| cell                                   | pair_type   | template       |   high |   low |
|:---------------------------------------|:------------|:---------------|-------:|------:|
| Qwen/Qwen2.5-14B-Instruct | cot        | B-swap-rev  | count_distinct |  26.7  | 25    |
| Qwen/Qwen2.5-14B-Instruct | cot        | B-swap-rev  | count_rows     |  18.9  | 14.4  |
| Qwen/Qwen2.5-14B-Instruct | direct     | B-swap-rev  | count_distinct |  36.7  | 25    |
| Qwen/Qwen2.5-14B-Instruct | direct     | B-swap-rev  | count_rows     |   3.33 |  5.56 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | B-swap-rev  | count_distinct |  38.3  | 38.3  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | B-swap-rev  | count_rows     |  18.9  | 14.4  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | B-swap-rev  | count_distinct |  33.3  | 20    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | B-swap-rev  | count_rows     |  12.2  | 13.3  |
| Qwen/Qwen3-32B-AWQ | cot               | B-swap-rev  | count_distinct |  88.3  | 85    |
| Qwen/Qwen3-32B-AWQ | cot               | B-swap-rev  | count_rows     |  81.1  | 71.1  |
| microsoft/Phi-4-reasoning | cot        | B-swap-rev  | count_distinct |  80    | 86.7  |
| microsoft/Phi-4-reasoning | cot        | B-swap-rev  | count_rows     |  93.3  | 93.3  |
| microsoft/Phi-4-reasoning | direct     | B-swap-rev  | count_distinct |  85    | 78.3  |
| microsoft/Phi-4-reasoning | direct     | B-swap-rev  | count_rows     |  92.2  | 92.2  |
| microsoft/phi-4 | cot                  | B-swap-rev  | count_distinct |  43.3  | 26.7  |
| microsoft/phi-4 | cot                  | B-swap-rev  | count_rows     |  36.7  | 24.4  |
| microsoft/phi-4 | direct               | B-swap-rev  | count_distinct |  43.3  | 33.3  |
| microsoft/phi-4 | direct               | B-swap-rev  | count_rows     |   6.67 |  7.78 |

## What wrong answers look like
Share of wrong answers equal to a shortcut (drop_city / drop_second_filter = one filter ignored; rows_not_distinct = counted rows instead of customers); over_pct = answer too large.

| cell                                   | twin   |   wrong |   over_pct |   =all_city_customers_pct |   =drop_city_pct |   =drop_second_filter_pct |   =rows_not_distinct_pct |
|:---------------------------------------|:-------|--------:|-----------:|--------------------------:|-----------------:|--------------------------:|-------------------------:|
| Qwen/Qwen2.5-14B-Instruct | cot        | high   |     109 |       22.9 |                     2.75  |             0    |                     2.75  |                    4.59  |
| Qwen/Qwen2.5-14B-Instruct | cot        | low    |     116 |       36.2 |                     3.45  |             0    |                     4.31  |                    0     |
| Qwen/Qwen2.5-14B-Instruct | direct     | high   |     125 |       84   |                     1.6   |             2.4  |                     1.6   |                    7.2   |
| Qwen/Qwen2.5-14B-Instruct | direct     | low    |     130 |       90.8 |                     3.08  |             0    |                     3.08  |                    4.62  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | high   |     107 |       73.8 |                     0.935 |             1.87 |                     0.935 |                    3.74  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | low    |     113 |       61.1 |                    11.5   |             0    |                    12.4   |                    8.85  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | high   |     119 |       89.9 |                     4.2   |             3.36 |                     4.2   |                   10.9   |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | low    |     126 |       86.5 |                    16.7   |             0    |                    18.3   |                   12.7   |
| Qwen/Qwen3-32B-AWQ | cot               | high   |      22 |       50   |                     0     |             0    |                     0     |                    0     |
| Qwen/Qwen3-32B-AWQ | cot               | low    |      26 |       76.9 |                     3.85  |             0    |                     7.69  |                    3.85  |
| microsoft/Phi-4-reasoning | cot        | high   |      18 |       27.8 |                     0     |             0    |                     0     |                    0     |
| microsoft/Phi-4-reasoning | cot        | low    |      12 |       25   |                     0     |             0    |                     0     |                    0     |
| microsoft/Phi-4-reasoning | direct     | high   |      16 |       37.5 |                     0     |             0    |                     0     |                    0     |
| microsoft/Phi-4-reasoning | direct     | low    |      17 |       23.5 |                     5.88  |             0    |                     5.88  |                    5.88  |
| microsoft/phi-4 | cot                  | high   |      89 |       47.2 |                     5.62  |             1.12 |                     5.62  |                   11.2   |
| microsoft/phi-4 | cot                  | low    |     111 |       42.3 |                     7.21  |             0    |                     7.21  |                   12.6   |
| microsoft/phi-4 | direct               | high   |     118 |       39   |                     0     |             2.54 |                     0     |                    0.847 |
| microsoft/phi-4 | direct               | low    |     123 |       46.3 |                     0     |             0    |                     2.44  |                    2.44  |

## Warnings

- Qwen/Qwen2.5-14B-Instruct | direct | B-swap-rev: floor (both twins < 20%) - uninformative
# Results

**Decision: n/a** - the GO rule applies to the main Type A pilot with full prompts; this run is a control or another pair family.

## Paired accuracy (low-M twin vs high-M twin)
Gap = acc_low - acc_high in percentage points, 95% bootstrap CI over pairs. low_only / high_only = discordant pairs. Holm correction within pair type. `split` breaks A-balanced pairs down by which side was the selective one in the low twin.

| model                         | mode   | pair_type   | split           |   pairs |   acc_low |   acc_high |   gap_pts |   ci_lo |   ci_hi |   low_only |   high_only |   mcnemar_p |   holm_p | passes   |
|:------------------------------|:-------|:------------|:----------------|--------:|----------:|-----------:|----------:|--------:|--------:|-----------:|------------:|------------:|---------:|:---------|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | all             |     200 |      35   |       33   |     2     |   -7    |   11    |         42 |          38 |      0.738  |    1     | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | small=customers |      83 |      38.6 |       32.5 |     6.02  |   -7.23 |   19.3  |         19 |          14 |      0.487  |    1     | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | small=products  |     117 |      32.5 |       33.3 |    -0.855 |  -12    |   10.3  |         23 |          24 |      1      |    1     | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | all             |     200 |      22   |       14   |     8     |    2    |   14    |         29 |          13 |      0.0195 |    0.273 | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | small=customers |      83 |      12   |       12   |     0     |   -7.23 |    7.23 |          5 |           5 |      1      |    1     | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | small=products  |     117 |      29.1 |       15.4 |    13.7   |    4.27 |   23.1  |         24 |           8 |      0.007  |    0.105 | True     |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | all             |     200 |      86   |       80.5 |     5.5   |   -2    |   13    |         35 |          24 |      0.193  |    1     | False    |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | small=customers |      83 |      90.4 |       80.7 |     9.64  |   -1.2  |   20.5  |         15 |           7 |      0.134  |    1     | False    |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | small=products  |     117 |      82.9 |       80.3 |     2.56  |   -7.69 |   12.8  |         20 |          17 |      0.743  |    1     | False    |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | all             |     200 |      93.5 |       87.5 |     6     |    0.5  |   11.5  |         23 |          11 |      0.0576 |    0.749 | False    |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | small=customers |      83 |      95.2 |       89.2 |     6.02  |   -2.41 |   14.5  |          9 |           4 |      0.267  |    1     | False    |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | small=products  |     117 |      92.3 |       86.3 |     5.98  |   -1.71 |   13.7  |         14 |           7 |      0.189  |    1     | False    |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | all             |     200 |      91.5 |       89   |     2.5   |   -3    |    8    |         19 |          14 |      0.487  |    1     | False    |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | small=customers |      83 |      92.8 |       90.4 |     2.41  |   -6.02 |   10.8  |          7 |           5 |      0.774  |    1     | False    |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | small=products  |     117 |      90.6 |       88   |     2.56  |   -5.13 |   10.3  |         12 |           9 |      0.664  |    1     | False    |

![paired accuracy](paired_accuracy.png)

## Within-pair effect (conditional logit, all cells pooled)

- **A-balanced** (per doubling of M_min): odds ratio **0.79** (95% CI 0.70-0.90, p = 0.00032, 248 informative pair-cells); resampling whole pairs: 95% CI 0.69-0.89, p = 0.001 (1000 resamples)

## Accuracy against a constant guess

A model that reads the data should beat the best constant guess; the most common answer shows whether it mostly repeats one number.

| cell                                   |   n |   accuracy_pct |   constant_guess_pct |   most_common_answer |   its_share_pct |
|:---------------------------------------|----:|---------------:|---------------------:|---------------------:|----------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | 400 |           34   |                   25 |                    2 |            24.4 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | 400 |           18   |                   25 |                    3 |            43.2 |
| Qwen/Qwen3-32B-AWQ | cot               | 400 |           83.2 |                   25 |                    3 |            27.2 |
| microsoft/Phi-4-reasoning | cot        | 400 |           90.5 |                   25 |                    2 |            26.1 |
| microsoft/Phi-4-reasoning | direct     | 400 |           90.2 |                   25 |                    2 |            27.8 |

## Effort and output health

| model                         | mode   | pair_type   | split           |   out_tok_low |   out_tok_high |   unparsed_pct |   truncated_pct |
|:------------------------------|:-------|:------------|:----------------|--------------:|---------------:|---------------:|----------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | all             |    880        |     920        |          0.5   |           0.5   |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | small=customers |    584        |     867        |          0     |           0     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | small=products  |      1.09e+03 |     958        |          0.855 |           0.855 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | all             |      6.21     |       6.26     |          0     |           0     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | small=customers |      6.46     |       6.33     |          0     |           0     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | small=products  |      6.04     |       6.21     |          0     |           0     |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | all             |      5.07e+03 |       5.03e+03 |          2.75  |           2.75  |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | small=customers |      4.73e+03 |       5.18e+03 |          3.01  |           3.01  |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced  | small=products  |      5.32e+03 |       4.92e+03 |          2.56  |           2.56  |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | all             |      4.64e+03 |       4.77e+03 |          0.25  |           0.25  |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | small=customers |      4.17e+03 |       4.66e+03 |          0     |           0     |
| microsoft/Phi-4-reasoning     | cot    | A-balanced  | small=products  |      4.97e+03 |       4.85e+03 |          0.427 |           0.427 |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | all             |      3.44e+03 |       3.8e+03  |          0     |           0     |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | small=customers |      3.15e+03 |       3.64e+03 |          0     |           0     |
| microsoft/Phi-4-reasoning     | direct | A-balanced  | small=products  |      3.65e+03 |       3.92e+03 |          0     |           0     |

## Accuracy by query template (%)

| cell                                   | pair_type   | template       |   high |   low |
|:---------------------------------------|:------------|:---------------|-------:|------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | count_distinct |   46.8 |  54.8 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced  | count_rows     |   26.8 |  26.1 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | count_distinct |   21   |  22.6 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-balanced  | count_rows     |   10.9 |  21.7 |
| Qwen/Qwen3-32B-AWQ | cot               | A-balanced  | count_distinct |   88.7 |  96.8 |
| Qwen/Qwen3-32B-AWQ | cot               | A-balanced  | count_rows     |   76.8 |  81.2 |
| microsoft/Phi-4-reasoning | cot        | A-balanced  | count_distinct |   88.7 |  93.5 |
| microsoft/Phi-4-reasoning | cot        | A-balanced  | count_rows     |   87   |  93.5 |
| microsoft/Phi-4-reasoning | direct     | A-balanced  | count_distinct |   88.7 |  90.3 |
| microsoft/Phi-4-reasoning | direct     | A-balanced  | count_rows     |   89.1 |  92   |

## What wrong answers look like
Share of wrong answers equal to a shortcut (drop_city / drop_second_filter = one filter ignored; rows_not_distinct = counted rows instead of customers); over_pct = answer too large.

| cell                                   | twin   |   wrong |   over_pct |   =all_city_customers_pct |   =drop_city_pct |   =drop_second_filter_pct |   =rows_not_distinct_pct |
|:---------------------------------------|:-------|--------:|-----------:|--------------------------:|-----------------:|--------------------------:|-------------------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | high   |     134 |       75.4 |                      5.22 |             0    |                      5.22 |                     5.22 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | low    |     128 |       66.4 |                      2.34 |             3.91 |                      6.25 |                     3.91 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | high   |     172 |       89   |                     16.9  |             1.74 |                     16.9  |                    10.5  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | low    |     156 |       87.2 |                     16.7  |             3.21 |                     16.7  |                     9.62 |
| Qwen/Qwen3-32B-AWQ | cot               | high   |      35 |       77.1 |                      0    |             0    |                      0    |                     2.86 |
| Qwen/Qwen3-32B-AWQ | cot               | low    |      21 |       61.9 |                      0    |             0    |                      0    |                     0    |
| microsoft/Phi-4-reasoning | cot        | high   |      25 |       44   |                      0    |             0    |                      0    |                     4    |
| microsoft/Phi-4-reasoning | cot        | low    |      12 |       16.7 |                      0    |             0    |                      0    |                     8.33 |
| microsoft/Phi-4-reasoning | direct     | high   |      22 |       31.8 |                      0    |             0    |                      0    |                     0    |
| microsoft/Phi-4-reasoning | direct     | low    |      17 |       11.8 |                      0    |             0    |                      0    |                     0    |

## Warnings

- none
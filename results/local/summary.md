# Results

**Decision: GO** - 3 model(s) pass the rule (gap >= 10 pts, McNemar p < 0.01) on Type A pairs: Qwen/Qwen2.5-72B-Instruct-AWQ, Qwen/Qwen3-32B, microsoft/Phi-4-reasoning.

## Paired accuracy (low-M twin vs high-M twin)
Gap = acc_low - acc_high in percentage points, 95% bootstrap CI over pairs. low_only / high_only = discordant pairs. Holm correction within pair type. `split` breaks A-balanced pairs down by which side was the selective one in the low twin.

| model                         | mode   | pair_type   | split   |   pairs |   acc_low |   acc_high |   gap_pts |   ci_lo |   ci_hi |   low_only |   high_only |   mcnemar_p |   holm_p | passes   |
|:------------------------------|:-------|:------------|:--------|--------:|----------:|-----------:|----------:|--------:|--------:|-----------:|------------:|------------:|---------:|:---------|
| Qwen/Qwen2.5-14B-Instruct     | cot    | A           | all     |     200 |      12.5 |        5.5 |       7   |    2    |    12.5 |         22 |           8 |    0.0161   | 0.0767   | False    |
| Qwen/Qwen2.5-14B-Instruct     | direct | A           | all     |     200 |      13   |        7.5 |       5.5 |    0.5  |    10.5 |         20 |           9 |    0.0614   | 0.123    | False    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A           | all     |     200 |      45   |       14.5 |      30.5 |   22    |    39   |         77 |          16 |    9.63e-11 | 9.63e-10 | True     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A           | all     |     200 |      23.5 |        8.5 |      15   |    9    |    21   |         37 |           7 |    5.3e-06  | 4.24e-05 | True     |
| Qwen/Qwen3-32B                | cot    | A           | all     |     196 |      96.9 |       77   |      19.9 |   13.8  |    26   |         44 |           5 |    7.6e-09  | 6.84e-08 | True     |
| Qwen/Qwen3-32B                | direct | A           | all     |     200 |      12.5 |        2   |      10.5 |    5.5  |    15.5 |         25 |           4 |    0.000104 | 0.000726 | True     |
| microsoft/Phi-4-reasoning     | cot    | A           | all     |     200 |      92.5 |       84.5 |       8   |    1.5  |    14.5 |         30 |          14 |    0.0226   | 0.0767   | False    |
| microsoft/Phi-4-reasoning     | direct | A           | all     |     200 |      96   |       84   |      12   |    6.49 |    18   |         31 |           7 |    0.000116 | 0.000726 | True     |
| microsoft/phi-4               | cot    | A           | all     |     200 |      39   |       31   |       8   |   -0.5  |    16.5 |         46 |          30 |    0.0846   | 0.123    | False    |
| microsoft/phi-4               | direct | A           | all     |     200 |      19   |       10   |       9   |    2    |    16   |         34 |          16 |    0.0153   | 0.0767   | False    |

![paired accuracy](paired_accuracy.png)

## Within-pair effect (conditional logit, all cells pooled)

- **A** (per doubling of M_min): odds ratio **0.69** (95% CI 0.65-0.74, p = 4.5e-27, 482 informative pair-cells); resampling whole pairs: 95% CI 0.65-0.74, p = 0.001 (1000 resamples)

## Accuracy against a constant guess

A model that reads the data should beat the best constant guess; the most common answer shows whether it mostly repeats one number.

| cell                                   |   n |   accuracy_pct |   constant_guess_pct |   most_common_answer |   its_share_pct |
|:---------------------------------------|----:|---------------:|---------------------:|---------------------:|----------------:|
| Qwen/Qwen2.5-14B-Instruct | cot        | 400 |           9    |                   25 |                    0 |            30.9 |
| Qwen/Qwen2.5-14B-Instruct | direct     | 400 |          10.2  |                   25 |                   12 |            36.8 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | 400 |          29.8  |                   25 |                    2 |            21.2 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | 400 |          16    |                   25 |                    3 |            43.8 |
| Qwen/Qwen3-32B | cot                   | 396 |          87.1  |                   25 |                    4 |            25.5 |
| Qwen/Qwen3-32B | direct                | 400 |           7.25 |                   25 |                    3 |            12   |
| microsoft/Phi-4-reasoning | cot        | 400 |          88.5  |                   25 |                    3 |            27.8 |
| microsoft/Phi-4-reasoning | direct     | 400 |          90    |                   25 |                    2 |            26.1 |
| microsoft/phi-4 | cot                  | 400 |          35    |                   25 |                    1 |            32.7 |
| microsoft/phi-4 | direct               | 400 |          14.5  |                   25 |                    0 |            32.8 |

## Effort and output health

| model                         | mode   | pair_type   | split   |   out_tok_low |   out_tok_high |   unparsed_pct |   truncated_pct |
|:------------------------------|:-------|:------------|:--------|--------------:|---------------:|---------------:|----------------:|
| Qwen/Qwen2.5-14B-Instruct     | cot    | A           | all     |    462        |       1.88e+03 |            3   |            3    |
| Qwen/Qwen2.5-14B-Instruct     | direct | A           | all     |      6.38     |       6.76     |            0   |            0    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A           | all     |    585        |       1.5e+03  |            1   |            1    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A           | all     |      6.01     |       6.58     |            0   |            0    |
| Qwen/Qwen3-32B                | cot    | A           | all     |      3.99e+03 |       6.78e+03 |            0   |            0    |
| Qwen/Qwen3-32B                | direct | A           | all     |      6.41     |       6.84     |            0   |            0    |
| microsoft/Phi-4-reasoning     | cot    | A           | all     |      3.93e+03 |       5.86e+03 |            0   |            0    |
| microsoft/Phi-4-reasoning     | direct | A           | all     |      2.84e+03 |       4.65e+03 |            0.5 |            0.75 |
| microsoft/phi-4               | cot    | A           | all     |    504        |       1.22e+03 |            1.5 |            1.5  |
| microsoft/phi-4               | direct | A           | all     |      6        |       6        |            0   |            0    |

## Accuracy by query template (%)

| cell                                   | pair_type   | template       |   high |   low |
|:---------------------------------------|:------------|:---------------|-------:|------:|
| Qwen/Qwen2.5-14B-Instruct | cot        | A           | count_distinct |  9.09  |  27.3 |
| Qwen/Qwen2.5-14B-Instruct | cot        | A           | count_rows     |  5.06  |  10.7 |
| Qwen/Qwen2.5-14B-Instruct | direct     | A           | count_distinct | 27.3   |  31.8 |
| Qwen/Qwen2.5-14B-Instruct | direct     | A           | count_rows     |  5.06  |  10.7 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A           | count_distinct | 22.7   |  50   |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A           | count_rows     | 13.5   |  44.4 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A           | count_distinct | 13.6   |  18.2 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A           | count_rows     |  7.87  |  24.2 |
| Qwen/Qwen3-32B | cot                   | A           | count_distinct | 81.8   | 100   |
| Qwen/Qwen3-32B | cot                   | A           | count_rows     | 76.4   |  96.6 |
| Qwen/Qwen3-32B | direct                | A           | count_distinct | 13.6   |  13.6 |
| Qwen/Qwen3-32B | direct                | A           | count_rows     |  0.562 |  12.4 |
| microsoft/Phi-4-reasoning | cot        | A           | count_distinct | 86.4   |  90.9 |
| microsoft/Phi-4-reasoning | cot        | A           | count_rows     | 84.3   |  92.7 |
| microsoft/Phi-4-reasoning | direct     | A           | count_distinct | 68.2   | 100   |
| microsoft/Phi-4-reasoning | direct     | A           | count_rows     | 86     |  95.5 |
| microsoft/phi-4 | cot                  | A           | count_distinct | 27.3   |  68.2 |
| microsoft/phi-4 | cot                  | A           | count_rows     | 31.5   |  35.4 |
| microsoft/phi-4 | direct               | A           | count_distinct | 36.4   |  31.8 |
| microsoft/phi-4 | direct               | A           | count_rows     |  6.74  |  17.4 |

## What wrong answers look like
Share of wrong answers equal to a shortcut (drop_city / drop_second_filter = one filter ignored; rows_not_distinct = counted rows instead of customers); over_pct = answer too large.

| cell                                   | twin   |   wrong |   over_pct |   =all_city_customers_pct |   =drop_city_pct |   =drop_second_filter_pct |   =rows_not_distinct_pct |
|:---------------------------------------|:-------|--------:|-----------:|--------------------------:|-----------------:|--------------------------:|-------------------------:|
| Qwen/Qwen2.5-14B-Instruct | cot        | high   |     177 |      78    |                     0     |            0.565 |                     0     |                    0.565 |
| Qwen/Qwen2.5-14B-Instruct | cot        | low    |     175 |       2.29 |                     0     |            0     |                     0     |                    0     |
| Qwen/Qwen2.5-14B-Instruct | direct     | high   |     185 |      98.4  |                     1.62  |            0     |                     1.62  |                    3.78  |
| Qwen/Qwen2.5-14B-Instruct | direct     | low    |     174 |      84.5  |                     0     |            7.47  |                     3.45  |                    5.75  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | high   |     169 |      89.9  |                     2.96  |            0     |                     2.96  |                    2.37  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | low    |     108 |      42.6  |                     2.78  |            1.85  |                     4.63  |                    6.48  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | high   |     183 |      91.8  |                     4.92  |            0     |                     4.92  |                    5.46  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | low    |     153 |      73.9  |                     4.58  |            9.8   |                     9.8   |                    4.58  |
| Qwen/Qwen3-32B | cot                   | high   |      45 |      95.6  |                     2.22  |            0     |                     2.22  |                    4.44  |
| Qwen/Qwen3-32B | cot                   | low    |       6 |      50    |                   nan     |            0     |                     0     |                  nan     |
| Qwen/Qwen3-32B | direct                | high   |     196 |      98    |                     5.1   |            0     |                     5.1   |                    2.55  |
| Qwen/Qwen3-32B | direct                | low    |     175 |      87.4  |                     2.29  |            7.43  |                     7.43  |                    8.57  |
| microsoft/Phi-4-reasoning | cot        | high   |      31 |      67.7  |                     0     |            3.23  |                     0     |                    6.45  |
| microsoft/Phi-4-reasoning | cot        | low    |      15 |      20    |                     0     |            0     |                     0     |                    6.67  |
| microsoft/Phi-4-reasoning | direct     | high   |      30 |      73.3  |                     0     |            0     |                     0     |                   23.3   |
| microsoft/Phi-4-reasoning | direct     | low    |       8 |      12.5  |                   nan     |            0     |                     0     |                  nan     |
| microsoft/phi-4 | cot                  | high   |     132 |      40.9  |                     0.758 |            0     |                     0.758 |                    4.55  |
| microsoft/phi-4 | cot                  | low    |     122 |       2.46 |                     0     |            0     |                     0     |                    0     |
| microsoft/phi-4 | direct               | high   |     180 |      54.4  |                     0     |            0     |                     0     |                    2.78  |
| microsoft/phi-4 | direct               | low    |     162 |      13    |                     0     |            1.85  |                     1.85  |                    1.23  |

## Warnings

- Qwen/Qwen2.5-14B-Instruct | cot | A: floor (both twins < 20%) - uninformative
- Qwen/Qwen2.5-14B-Instruct | direct | A: floor (both twins < 20%) - uninformative
- Qwen/Qwen3-32B | direct | A: floor (both twins < 20%) - uninformative
- microsoft/phi-4 | direct | A: floor (both twins < 20%) - uninformative
- 4 jobs ended in API errors and are excluded; re-run ijoin.run to retry them
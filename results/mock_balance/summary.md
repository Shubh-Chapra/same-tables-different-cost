# Results

**Decision: n/a** - the GO rule applies to the main Type A pilot with full prompts; this run is a control or another pair family.

## Paired accuracy (low-M twin vs high-M twin)
Gap = acc_low - acc_high in percentage points, 95% bootstrap CI over pairs. low_only / high_only = discordant pairs. Holm correction within pair type. `split` breaks A-balanced pairs down by which side was the selective one in the low twin.

| model          | mode   | pair_type   | split           |   pairs |   acc_low |   acc_high |   gap_pts |   ci_lo |   ci_hi |   low_only |   high_only |   mcnemar_p |   holm_p | passes   |
|:---------------|:-------|:------------|:----------------|--------:|----------:|-----------:|----------:|--------:|--------:|-----------:|------------:|------------:|---------:|:---------|
| mock/flat      | cot    | A-balanced  | all             |     150 |      58   |       64   |     -6    |  -16.7  |    4.67 |         30 |          39 |    0.336    | 1        | False    |
| mock/flat      | cot    | A-balanced  | small=customers |      72 |      59.7 |       65.3 |     -5.56 |  -22.2  |   11.1  |         17 |          21 |    0.627    | 1        | False    |
| mock/flat      | cot    | A-balanced  | small=products  |      78 |      56.4 |       62.8 |     -6.41 |  -20.5  |    7.69 |         13 |          18 |    0.473    | 1        | False    |
| mock/flat      | cot    | B-swap      | all             |     150 |      68.7 |       56   |     12.7  |    2    |   23.3  |         45 |          26 |    0.0319   | 0.128    | False    |
| mock/flat      | direct | A-balanced  | all             |     150 |      62.7 |       61.3 |      1.33 |   -9.33 |   12    |         34 |          32 |    0.902    | 1        | False    |
| mock/flat      | direct | A-balanced  | small=customers |      72 |      68.1 |       58.3 |      9.72 |   -5.56 |   25    |         20 |          13 |    0.296    | 1        | False    |
| mock/flat      | direct | A-balanced  | small=products  |      78 |      57.7 |       64.1 |     -6.41 |  -20.5  |    7.69 |         14 |          19 |    0.487    | 1        | False    |
| mock/flat      | direct | B-swap      | all             |     150 |      52.7 |       56.7 |     -4    |  -16    |    8    |         38 |          44 |    0.581    | 1        | False    |
| mock/sensitive | cot    | A-balanced  | all             |     150 |      62   |       28   |     34    |   22.7  |   44.7  |         68 |          17 |    2.18e-08 | 2.61e-07 | True     |
| mock/sensitive | cot    | A-balanced  | small=customers |      72 |      61.1 |       20.8 |     40.3  |   25    |   55.6  |         36 |           7 |    8.96e-06 | 9.86e-05 | True     |
| mock/sensitive | cot    | A-balanced  | small=products  |      78 |      62.8 |       34.6 |     28.2  |   12.8  |   43.6  |         32 |          10 |    0.000941 | 0.00753  | True     |
| mock/sensitive | cot    | B-swap      | all             |     150 |      64   |       60   |      4    |   -7.33 |   14.7  |         39 |          33 |    0.556    | 1        | False    |
| mock/sensitive | direct | A-balanced  | all             |     150 |      59.3 |       37.3 |     22    |   11.3  |   32.7  |         53 |          20 |    0.000142 | 0.00142  | True     |
| mock/sensitive | direct | A-balanced  | small=customers |      72 |      52.8 |       34.7 |     18.1  |    1.39 |   34.7  |         26 |          13 |    0.0533   | 0.373    | False    |
| mock/sensitive | direct | A-balanced  | small=products  |      78 |      65.4 |       39.7 |     25.6  |   12.8  |   38.5  |         27 |           7 |    0.000821 | 0.00739  | True     |
| mock/sensitive | direct | B-swap      | all             |     150 |      64   |       62   |      2    |   -8.67 |   12.7  |         36 |          33 |    0.81     | 1        | False    |

![paired accuracy](paired_accuracy.png)

## Within-pair effect (conditional logit, all cells pooled)

- **A-balanced** (per doubling of M_min): odds ratio **0.81** (95% CI 0.74-0.89, p = 9.5e-06, 293 informative pair-cells)
- **B-swap** (per doubling of M_surface): odds ratio **0.96** (95% CI 0.89-1.03, p = 0.25, 294 informative pair-cells)

## Accuracy against a constant guess

A model that reads the data should beat the best constant guess; the most common answer shows whether it mostly repeats one number.

| cell                    |   n |   accuracy_pct |   constant_guess_pct |   most_common_answer |   its_share_pct |
|:------------------------|----:|---------------:|---------------------:|---------------------:|----------------:|
| mock/flat | cot         | 600 |           61.7 |                 25.3 |                    3 |            21   |
| mock/flat | direct      | 600 |           58.3 |                 25.3 |                    2 |            20.3 |
| mock/sensitive | cot    | 600 |           53.5 |                 25.3 |                    2 |            23.5 |
| mock/sensitive | direct | 600 |           55.7 |                 25.3 |                    2 |            20.7 |

## Effort and output health

| model          | mode   | pair_type   | split           |   out_tok_low |   out_tok_high |   unparsed_pct |   truncated_pct |
|:---------------|:-------|:------------|:----------------|--------------:|---------------:|---------------:|----------------:|
| mock/flat      | cot    | A-balanced  | all             |             5 |              5 |              0 |               0 |
| mock/flat      | cot    | A-balanced  | small=customers |             5 |              5 |              0 |               0 |
| mock/flat      | cot    | A-balanced  | small=products  |             5 |              5 |              0 |               0 |
| mock/flat      | cot    | B-swap      | all             |             5 |              5 |              0 |               0 |
| mock/flat      | direct | A-balanced  | all             |             5 |              5 |              0 |               0 |
| mock/flat      | direct | A-balanced  | small=customers |             5 |              5 |              0 |               0 |
| mock/flat      | direct | A-balanced  | small=products  |             5 |              5 |              0 |               0 |
| mock/flat      | direct | B-swap      | all             |             5 |              5 |              0 |               0 |
| mock/sensitive | cot    | A-balanced  | all             |             5 |              5 |              0 |               0 |
| mock/sensitive | cot    | A-balanced  | small=customers |             5 |              5 |              0 |               0 |
| mock/sensitive | cot    | A-balanced  | small=products  |             5 |              5 |              0 |               0 |
| mock/sensitive | cot    | B-swap      | all             |             5 |              5 |              0 |               0 |
| mock/sensitive | direct | A-balanced  | all             |             5 |              5 |              0 |               0 |
| mock/sensitive | direct | A-balanced  | small=customers |             5 |              5 |              0 |               0 |
| mock/sensitive | direct | A-balanced  | small=products  |             5 |              5 |              0 |               0 |
| mock/sensitive | direct | B-swap      | all             |             5 |              5 |              0 |               0 |

## Accuracy by query template (%)

| cell                    | pair_type   | template       |   high |   low |
|:------------------------|:------------|:---------------|-------:|------:|
| mock/flat | cot         | A-balanced  | count_distinct |   54.3 |  74.3 |
| mock/flat | cot         | A-balanced  | count_rows     |   67   |  53   |
| mock/flat | cot         | B-swap      | count_distinct |   58.3 |  66.7 |
| mock/flat | cot         | B-swap      | count_rows     |   54.4 |  70   |
| mock/flat | direct      | A-balanced  | count_distinct |   57.1 |  62.9 |
| mock/flat | direct      | A-balanced  | count_rows     |   62.6 |  62.6 |
| mock/flat | direct      | B-swap      | count_distinct |   60   |  53.3 |
| mock/flat | direct      | B-swap      | count_rows     |   54.4 |  52.2 |
| mock/sensitive | cot    | A-balanced  | count_distinct |   25.7 |  74.3 |
| mock/sensitive | cot    | A-balanced  | count_rows     |   28.7 |  58.3 |
| mock/sensitive | cot    | B-swap      | count_distinct |   58.3 |  61.7 |
| mock/sensitive | cot    | B-swap      | count_rows     |   61.1 |  65.6 |
| mock/sensitive | direct | A-balanced  | count_distinct |   34.3 |  54.3 |
| mock/sensitive | direct | A-balanced  | count_rows     |   38.3 |  60.9 |
| mock/sensitive | direct | B-swap      | count_distinct |   61.7 |  70   |
| mock/sensitive | direct | B-swap      | count_rows     |   62.2 |  60   |

## What wrong answers look like
Share of wrong answers equal to a shortcut (drop_city / drop_second_filter = one filter ignored; rows_not_distinct = counted rows instead of customers); over_pct = answer too large.

| cell                    | twin   |   wrong |   over_pct |   =all_city_customers_pct |   =drop_city_pct |   =drop_second_filter_pct |   =rows_not_distinct_pct |
|:------------------------|:-------|--------:|-----------:|--------------------------:|-----------------:|--------------------------:|-------------------------:|
| mock/flat | cot         | high   |     120 |       55.8 |                      5    |             3.33 |                      5    |                     6.67 |
| mock/flat | cot         | low    |     110 |       67.3 |                     11.8  |             4.55 |                     18.2  |                     9.09 |
| mock/flat | direct      | high   |     123 |       56.1 |                      3.25 |             4.07 |                      3.25 |                     5.69 |
| mock/flat | direct      | low    |     127 |       59.1 |                      6.3  |             4.72 |                     11.8  |                     9.45 |
| mock/sensitive | cot    | high   |     168 |       58.3 |                      3.57 |             1.19 |                      3.57 |                     2.98 |
| mock/sensitive | cot    | low    |     111 |       62.2 |                      3.6  |             3.6  |                      4.5  |                     3.6  |
| mock/sensitive | direct | high   |     151 |       61.6 |                      9.93 |             2.65 |                      9.93 |                     7.95 |
| mock/sensitive | direct | low    |     115 |       55.7 |                      5.22 |             1.74 |                      9.57 |                     4.35 |

## Warnings

- none
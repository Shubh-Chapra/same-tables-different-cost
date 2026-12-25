# Results

**Decision: n/a** - the GO rule applies to the main Type A pilot with full prompts; this run is a control or another pair family.

## Paired accuracy (low-M twin vs high-M twin)
Gap = acc_low - acc_high in percentage points, 95% bootstrap CI over pairs. low_only / high_only = discordant pairs. Holm correction within pair type. `split` breaks A-balanced pairs down by which side was the selective one in the low twin.

| model          | mode   | pair_type   | split           |   pairs |   acc_low |   acc_high |   gap_pts |   ci_lo |   ci_hi |   low_only |   high_only |   mcnemar_p |   holm_p | passes   |
|:---------------|:-------|:------------|:----------------|--------:|----------:|-----------:|----------:|--------:|--------:|-----------:|------------:|------------:|---------:|:---------|
| mock/flat      | cot    | A-balanced  | all             |     150 |      58   |       59.3 |    -1.33  | -12     |    9.33 |         32 |          34 |    0.902    | 1        | False    |
| mock/flat      | cot    | A-balanced  | small=customers |      78 |      53.8 |       60.3 |    -6.41  | -20.5   |    7.69 |         15 |          20 |    0.5      | 1        | False    |
| mock/flat      | cot    | A-balanced  | small=products  |      72 |      62.5 |       58.3 |     4.17  | -11.1   |   19.4  |         17 |          14 |    0.72     | 1        | False    |
| mock/flat      | cot    | B-swap      | all             |     150 |      58.7 |       71.3 |   -12.7   | -23.3   |   -2    |         25 |          44 |    0.0295   | 0.118    | False    |
| mock/flat      | direct | A-balanced  | all             |     150 |      69.3 |       60   |     9.33  |  -0.667 |   19.3  |         37 |          23 |    0.0925   | 0.555    | False    |
| mock/flat      | direct | A-balanced  | small=customers |      78 |      69.2 |       56.4 |    12.8   |  -1.28  |   26.9  |         21 |          11 |    0.11     | 0.555    | False    |
| mock/flat      | direct | A-balanced  | small=products  |      72 |      69.4 |       63.9 |     5.56  |  -8.33  |   19.4  |         16 |          12 |    0.572    | 1        | False    |
| mock/flat      | direct | B-swap      | all             |     150 |      49.3 |       61.3 |   -12     | -22.7   |   -1.33 |         26 |          44 |    0.0414   | 0.124    | False    |
| mock/sensitive | cot    | A-balanced  | all             |     150 |      56.7 |       32.7 |    24     |  12.7   |   35.3  |         61 |          25 |    0.00013  | 0.0013   | True     |
| mock/sensitive | cot    | A-balanced  | small=customers |      78 |      55.1 |       32.1 |    23.1   |   7.69  |   38.5  |         31 |          13 |    0.00956  | 0.0669   | True     |
| mock/sensitive | cot    | A-balanced  | small=products  |      72 |      58.3 |       33.3 |    25     |   8.33  |   41.7  |         30 |          12 |    0.00792  | 0.0633   | True     |
| mock/sensitive | cot    | B-swap      | all             |     150 |      60   |       60.7 |    -0.667 | -12.7   |   10.7  |         38 |          39 |    1        | 1        | False    |
| mock/sensitive | direct | A-balanced  | all             |     150 |      66.7 |       32.7 |    34     |  23.3   |   44.7  |         67 |          16 |    1.39e-08 | 1.67e-07 | True     |
| mock/sensitive | direct | A-balanced  | small=customers |      78 |      66.7 |       30.8 |    35.9   |  21.8   |   50    |         36 |           8 |    2.54e-05 | 0.00028  | True     |
| mock/sensitive | direct | A-balanced  | small=products  |      72 |      66.7 |       34.7 |    31.9   |  16.7   |   47.2  |         31 |           8 |    0.000294 | 0.00265  | True     |
| mock/sensitive | direct | B-swap      | all             |     150 |      56.7 |       53.3 |     3.33  |  -8     |   14.7  |         41 |          36 |    0.649    | 1        | False    |

![paired accuracy](paired_accuracy.png)

## Within-pair effect (conditional logit, all cells pooled)

- **A-balanced** (per doubling of M_min): odds ratio **0.76** (95% CI 0.69-0.84, p = 2.5e-08, 295 informative pair-cells)
- **B-swap** (per doubling of M_surface): odds ratio **1.08** (95% CI 1.00-1.17, p = 0.05, 293 informative pair-cells)

## Accuracy against a constant guess

A model that reads the data should beat the best constant guess; the most common answer shows whether it mostly repeats one number.

| cell                    |   n |   accuracy_pct |   constant_guess_pct |   most_common_answer |   its_share_pct |
|:------------------------|----:|---------------:|---------------------:|---------------------:|----------------:|
| mock/flat | cot         | 600 |           61.8 |                 25.3 |                    3 |            21.2 |
| mock/flat | direct      | 600 |           60   |                 25.3 |                    2 |            22.2 |
| mock/sensitive | cot    | 600 |           52.5 |                 25.3 |                    2 |            21.5 |
| mock/sensitive | direct | 600 |           52.3 |                 25.3 |                    1 |            21.7 |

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
| mock/flat | cot         | A-balanced  | count_distinct |   65.9 |  65.9 |
| mock/flat | cot         | A-balanced  | count_rows     |   56.9 |  55   |
| mock/flat | cot         | B-swap      | count_distinct |   78.6 |  60.7 |
| mock/flat | cot         | B-swap      | count_rows     |   67   |  57.4 |
| mock/flat | direct      | A-balanced  | count_distinct |   68.3 |  80.5 |
| mock/flat | direct      | A-balanced  | count_rows     |   56.9 |  65.1 |
| mock/flat | direct      | B-swap      | count_distinct |   67.9 |  32.1 |
| mock/flat | direct      | B-swap      | count_rows     |   57.4 |  59.6 |
| mock/sensitive | cot    | A-balanced  | count_distinct |   36.6 |  70.7 |
| mock/sensitive | cot    | A-balanced  | count_rows     |   31.2 |  51.4 |
| mock/sensitive | cot    | B-swap      | count_distinct |   62.5 |  58.9 |
| mock/sensitive | cot    | B-swap      | count_rows     |   59.6 |  60.6 |
| mock/sensitive | direct | A-balanced  | count_distinct |   46.3 |  63.4 |
| mock/sensitive | direct | A-balanced  | count_rows     |   27.5 |  67.9 |
| mock/sensitive | direct | B-swap      | count_distinct |   55.4 |  62.5 |
| mock/sensitive | direct | B-swap      | count_rows     |   52.1 |  53.2 |

## What wrong answers look like
Share of wrong answers equal to a shortcut (drop_city / drop_second_filter = one filter ignored; rows_not_distinct = counted rows instead of customers); over_pct = answer too large.

| cell                    | twin   |   wrong |   over_pct |   =all_city_customers_pct |   =drop_city_pct |   =drop_second_filter_pct |   =rows_not_distinct_pct |
|:------------------------|:-------|--------:|-----------:|--------------------------:|-----------------:|--------------------------:|-------------------------:|
| mock/flat | cot         | high   |     104 |       58.7 |                      5.77 |             1.92 |                      5.77 |                    8.65  |
| mock/flat | cot         | low    |     125 |       55.2 |                      8    |             4    |                     11.2  |                    9.6   |
| mock/flat | direct      | high   |     118 |       58.5 |                      4.24 |             2.54 |                      4.24 |                    0.847 |
| mock/flat | direct      | low    |     122 |       64.8 |                      9.02 |             1.64 |                     10.7  |                    4.1   |
| mock/sensitive | cot    | high   |     160 |       58.8 |                      4.38 |             3.12 |                      4.38 |                    5.62  |
| mock/sensitive | cot    | low    |     125 |       60.8 |                      7.2  |             5.6  |                     10.4  |                    4.8   |
| mock/sensitive | direct | high   |     171 |       59.1 |                      5.85 |             4.09 |                      5.85 |                    4.68  |
| mock/sensitive | direct | low    |     115 |       56.5 |                      5.22 |             2.61 |                      6.96 |                    5.22  |

## Warnings

- none
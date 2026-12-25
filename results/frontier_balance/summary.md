# Results

**Decision: n/a** - the GO rule applies to the main Type A pilot with full prompts; this run is a control or another pair family.

## Paired accuracy (low-M twin vs high-M twin)
Gap = acc_low - acc_high in percentage points, 95% bootstrap CI over pairs. low_only / high_only = discordant pairs. Holm correction within pair type. `split` breaks A-balanced pairs down by which side was the selective one in the low twin.

| model             | mode    | pair_type   | split           |   pairs |   acc_low |   acc_high |   gap_pts |   ci_lo |   ci_hi |   low_only |   high_only |   mcnemar_p |   holm_p | passes   |
|:------------------|:--------|:------------|:----------------|--------:|----------:|-----------:|----------:|--------:|--------:|-----------:|------------:|------------:|---------:|:---------|
| claude-haiku-5-5  | cot     | A-balanced  | all             |     150 |     100   |      100   |     0     |    0    |     0   |          0 |           0 |      1      |   1      | False    |
| claude-haiku-5-5  | cot     | A-balanced  | small=customers |      72 |     100   |      100   |     0     |    0    |     0   |          0 |           0 |      1      |   1      | False    |
| claude-haiku-5-5  | cot     | A-balanced  | small=products  |      78 |     100   |      100   |     0     |    0    |     0   |          0 |           0 |      1      |   1      | False    |
| claude-haiku-5-5  | cot     | B-swap      | all             |     150 |     100   |      100   |     0     |    0    |     0   |          0 |           0 |      1      |   1      | False    |
| claude-haiku-5-5  | cot_low | A-balanced  | all             |     150 |     100   |      100   |     0     |    0    |     0   |          0 |           0 |      1      |   1      | False    |
| claude-haiku-5-5  | cot_low | A-balanced  | small=customers |      72 |     100   |      100   |     0     |    0    |     0   |          0 |           0 |      1      |   1      | False    |
| claude-haiku-5-5  | cot_low | A-balanced  | small=products  |      78 |     100   |      100   |     0     |    0    |     0   |          0 |           0 |      1      |   1      | False    |
| claude-haiku-5-5  | cot_low | B-swap      | all             |     150 |      99.3 |       99.3 |     0     |   -2    |     2   |          1 |           1 |      1      |   1      | False    |
| claude-haiku-5-5  | direct  | A-balanced  | all             |     150 |      57.3 |       56.7 |     0.667 |  -10    |    11.3 |         35 |          34 |      1      |   1      | False    |
| claude-haiku-5-5  | direct  | A-balanced  | small=customers |      72 |      63.9 |       59.7 |     4.17  |  -11.1  |    19.4 |         18 |          15 |      0.728  |   1      | False    |
| claude-haiku-5-5  | direct  | A-balanced  | small=products  |      78 |      51.3 |       53.8 |    -2.56  |  -17.9  |    12.8 |         17 |          19 |      0.868  |   1      | False    |
| claude-haiku-5-5  | direct  | B-swap      | all             |     150 |      66   |       52   |    14     |    3.33 |    24.7 |         44 |          23 |      0.0139 |   0.0697 | False    |
| claude-sonnet-5-5 | cot     | A-balanced  | all             |     150 |     100   |      100   |     0     |    0    |     0   |          0 |           0 |      1      |   1      | False    |
| claude-sonnet-5-5 | cot     | A-balanced  | small=customers |      72 |     100   |      100   |     0     |    0    |     0   |          0 |           0 |      1      |   1      | False    |
| claude-sonnet-5-5 | cot     | A-balanced  | small=products  |      78 |     100   |      100   |     0     |    0    |     0   |          0 |           0 |      1      |   1      | False    |
| claude-sonnet-5-5 | cot     | B-swap      | all             |     150 |     100   |      100   |     0     |    0    |     0   |          0 |           0 |      1      |   1      | False    |
| claude-sonnet-5-5 | direct  | A-balanced  | all             |     150 |     100   |      100   |     0     |    0    |     0   |          0 |           0 |      1      |   1      | False    |
| claude-sonnet-5-5 | direct  | A-balanced  | small=customers |      72 |     100   |      100   |     0     |    0    |     0   |          0 |           0 |      1      |   1      | False    |
| claude-sonnet-5-5 | direct  | A-balanced  | small=products  |      78 |     100   |      100   |     0     |    0    |     0   |          0 |           0 |      1      |   1      | False    |
| claude-sonnet-5-5 | direct  | B-swap      | all             |     150 |     100   |      100   |     0     |    0    |     0   |          0 |           0 |      1      |   1      | False    |

![paired accuracy](paired_accuracy.png)

## Within-pair effect (conditional logit, all cells pooled)

- **A-balanced** (per doubling of M_min): odds ratio **1.01** (95% CI 0.84-1.21, p = 0.94, 69 informative pair-cells); resampling whole pairs: 95% CI 0.83-1.20, p = 0.96 (1000 resamples)
- **B-swap** (per doubling of M_surface): odds ratio **0.82** (95% CI 0.69-0.96, p = 0.016, 69 informative pair-cells); resampling whole pairs: 95% CI 0.68-0.96, p = 0.014 (1000 resamples)

## Accuracy against a constant guess

A model that reads the data should beat the best constant guess; the most common answer shows whether it mostly repeats one number.

| cell                       |   n |   accuracy_pct |   constant_guess_pct |   most_common_answer |   its_share_pct |
|:---------------------------|----:|---------------:|---------------------:|---------------------:|----------------:|
| claude-haiku-5-5 | cot     | 600 |          100   |                 25.3 |                    1 |            25.3 |
| claude-haiku-5-5 | cot_low | 600 |           99.7 |                 25.3 |                    2 |            25.5 |
| claude-haiku-5-5 | direct  | 600 |           58   |                 25.3 |                    2 |            22.8 |
| claude-sonnet-5-5 | cot    | 600 |          100   |                 25.3 |                    1 |            25.3 |
| claude-sonnet-5-5 | direct | 600 |          100   |                 25.3 |                    1 |            25.3 |

## Effort and output health

| model             | mode    | pair_type   | split           |   out_tok_low |   out_tok_high |   unparsed_pct |   truncated_pct |
|:------------------|:--------|:------------|:----------------|--------------:|---------------:|---------------:|----------------:|
| claude-haiku-5-5  | cot     | A-balanced  | all             |    982        |       1.11e+03 |              0 |               0 |
| claude-haiku-5-5  | cot     | A-balanced  | small=customers |    673        |       1.09e+03 |              0 |               0 |
| claude-haiku-5-5  | cot     | A-balanced  | small=products  |      1.27e+03 |       1.12e+03 |              0 |               0 |
| claude-haiku-5-5  | cot     | B-swap      | all             |    566        |       1.09e+03 |              0 |               0 |
| claude-haiku-5-5  | cot_low | A-balanced  | all             |    735        |     819        |              0 |               0 |
| claude-haiku-5-5  | cot_low | A-balanced  | small=customers |    488        |     770        |              0 |               0 |
| claude-haiku-5-5  | cot_low | A-balanced  | small=products  |    963        |     865        |              0 |               0 |
| claude-haiku-5-5  | cot_low | B-swap      | all             |    488        |     866        |              0 |               0 |
| claude-haiku-5-5  | direct  | A-balanced  | all             |    110        |     205        |              0 |               0 |
| claude-haiku-5-5  | direct  | A-balanced  | small=customers |     89        |     197        |              0 |               0 |
| claude-haiku-5-5  | direct  | A-balanced  | small=products  |    130        |     212        |              0 |               0 |
| claude-haiku-5-5  | direct  | B-swap      | all             |    104        |     117        |              0 |               0 |
| claude-sonnet-5-5 | cot     | A-balanced  | all             |    206        |     377        |              0 |               0 |
| claude-sonnet-5-5 | cot     | A-balanced  | small=customers |    170        |     368        |              0 |               0 |
| claude-sonnet-5-5 | cot     | A-balanced  | small=products  |    239        |     385        |              0 |               0 |
| claude-sonnet-5-5 | cot     | B-swap      | all             |    187        |     241        |              0 |               0 |
| claude-sonnet-5-5 | direct  | A-balanced  | all             |    125        |     194        |              0 |               0 |
| claude-sonnet-5-5 | direct  | A-balanced  | small=customers |    122        |     193        |              0 |               0 |
| claude-sonnet-5-5 | direct  | A-balanced  | small=products  |    128        |     195        |              0 |               0 |
| claude-sonnet-5-5 | direct  | B-swap      | all             |    128        |     129        |              0 |               0 |

## Accuracy by query template (%)

| cell                       | pair_type   | template       |   high |   low |
|:---------------------------|:------------|:---------------|-------:|------:|
| claude-haiku-5-5 | cot     | A-balanced  | count_distinct |  100   | 100   |
| claude-haiku-5-5 | cot     | A-balanced  | count_rows     |  100   | 100   |
| claude-haiku-5-5 | cot     | B-swap      | count_distinct |  100   | 100   |
| claude-haiku-5-5 | cot     | B-swap      | count_rows     |  100   | 100   |
| claude-haiku-5-5 | cot_low | A-balanced  | count_distinct |  100   | 100   |
| claude-haiku-5-5 | cot_low | A-balanced  | count_rows     |  100   | 100   |
| claude-haiku-5-5 | cot_low | B-swap      | count_distinct |   98.3 | 100   |
| claude-haiku-5-5 | cot_low | B-swap      | count_rows     |  100   |  98.9 |
| claude-haiku-5-5 | direct  | A-balanced  | count_distinct |   54.3 |  45.7 |
| claude-haiku-5-5 | direct  | A-balanced  | count_rows     |   57.4 |  60.9 |
| claude-haiku-5-5 | direct  | B-swap      | count_distinct |   43.3 |  63.3 |
| claude-haiku-5-5 | direct  | B-swap      | count_rows     |   57.8 |  67.8 |
| claude-sonnet-5-5 | cot    | A-balanced  | count_distinct |  100   | 100   |
| claude-sonnet-5-5 | cot    | A-balanced  | count_rows     |  100   | 100   |
| claude-sonnet-5-5 | cot    | B-swap      | count_distinct |  100   | 100   |
| claude-sonnet-5-5 | cot    | B-swap      | count_rows     |  100   | 100   |
| claude-sonnet-5-5 | direct | A-balanced  | count_distinct |  100   | 100   |
| claude-sonnet-5-5 | direct | A-balanced  | count_rows     |  100   | 100   |
| claude-sonnet-5-5 | direct | B-swap      | count_distinct |  100   | 100   |
| claude-sonnet-5-5 | direct | B-swap      | count_rows     |  100   | 100   |

## What wrong answers look like
Share of wrong answers equal to a shortcut (drop_city / drop_second_filter = one filter ignored; rows_not_distinct = counted rows instead of customers); over_pct = answer too large.

| cell                       | twin   |   wrong |   over_pct |   =all_city_customers_pct |   =drop_city_pct |   =drop_second_filter_pct |   =rows_not_distinct_pct |
|:---------------------------|:-------|--------:|-----------:|--------------------------:|-----------------:|--------------------------:|-------------------------:|
| claude-haiku-5-5 | cot_low | high   |       1 |      100   |                      0    |                0 |                      0    |                     0    |
| claude-haiku-5-5 | cot_low | low    |       1 |      100   |                    nan    |                0 |                      0    |                   nan    |
| claude-haiku-5-5 | direct  | high   |     137 |       43.8 |                      0.73 |                0 |                      0.73 |                     2.19 |
| claude-haiku-5-5 | direct  | low    |     115 |       57.4 |                      4.35 |                0 |                      9.57 |                     6.09 |

## Warnings

- claude-haiku-5-5 | cot | A-balanced: ceiling (both twins > 95%) - uninformative
- claude-haiku-5-5 | cot | B-swap: ceiling (both twins > 95%) - uninformative
- claude-haiku-5-5 | cot_low | A-balanced: ceiling (both twins > 95%) - uninformative
- claude-haiku-5-5 | cot_low | B-swap: ceiling (both twins > 95%) - uninformative
- claude-sonnet-5-5 | cot | A-balanced: ceiling (both twins > 95%) - uninformative
- claude-sonnet-5-5 | cot | B-swap: ceiling (both twins > 95%) - uninformative
- claude-sonnet-5-5 | direct | A-balanced: ceiling (both twins > 95%) - uninformative
- claude-sonnet-5-5 | direct | B-swap: ceiling (both twins > 95%) - uninformative
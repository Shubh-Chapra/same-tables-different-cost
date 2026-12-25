# Results

**Decision: n/a** - the GO rule applies to the main Type A pilot with full prompts; this run is a control or another pair family.

## Paired accuracy (low-M twin vs high-M twin)
Gap = acc_low - acc_high in percentage points, 95% bootstrap CI over pairs. low_only / high_only = discordant pairs. Holm correction within pair type. `split` breaks A-balanced pairs down by which side was the selective one in the low twin.

| model            | mode   | pair_type   | split   |   pairs |   acc_low |   acc_high |   gap_pts |   ci_lo |   ci_hi |   low_only |   high_only |   mcnemar_p |   holm_p | passes   |
|:-----------------|:-------|:------------|:--------|--------:|----------:|-----------:|----------:|--------:|--------:|-----------:|------------:|------------:|---------:|:---------|
| claude-haiku-5-5 | cot    | B-swap-rev  | all     |     150 |       100 |      100   |      0    |       0 |       0 |          0 |           0 |       1     |    1     | False    |
| claude-haiku-5-5 | direct | B-swap-rev  | all     |     150 |        46 |       39.3 |      6.67 |      -4 |      18 |         40 |          30 |       0.282 |    0.564 | False    |

![paired accuracy](paired_accuracy.png)

## Within-pair effect (conditional logit, all cells pooled)

- **B-swap-rev** (per doubling of M_surface): odds ratio **1.09** (95% CI 0.93-1.28, p = 0.28, 70 informative pair-cells); resampling whole pairs: 95% CI 0.93-1.30, p = 0.25 (1000 resamples)

## Accuracy against a constant guess

A model that reads the data should beat the best constant guess; the most common answer shows whether it mostly repeats one number.

| cell                      |   n |   accuracy_pct |   constant_guess_pct |   most_common_answer |   its_share_pct |
|:--------------------------|----:|---------------:|---------------------:|---------------------:|----------------:|
| claude-haiku-5-5 | cot    | 300 |          100   |                 25.3 |                    2 |            25.3 |
| claude-haiku-5-5 | direct | 300 |           42.7 |                 25.3 |                    3 |            20.3 |

## Effort and output health

| model            | mode   | pair_type   | split   |   out_tok_low |   out_tok_high |   unparsed_pct |   truncated_pct |
|:-----------------|:-------|:------------|:--------|--------------:|---------------:|---------------:|----------------:|
| claude-haiku-5-5 | cot    | B-swap-rev  | all     |         718   |          862   |              0 |               0 |
| claude-haiku-5-5 | direct | B-swap-rev  | all     |          72.4 |           58.4 |              0 |               0 |

## Accuracy by query template (%)

| cell                      | pair_type   | template       |   high |   low |
|:--------------------------|:------------|:---------------|-------:|------:|
| claude-haiku-5-5 | cot    | B-swap-rev  | count_distinct |  100   | 100   |
| claude-haiku-5-5 | cot    | B-swap-rev  | count_rows     |  100   | 100   |
| claude-haiku-5-5 | direct | B-swap-rev  | count_distinct |   50   |  43.3 |
| claude-haiku-5-5 | direct | B-swap-rev  | count_rows     |   32.2 |  47.8 |

## What wrong answers look like
Share of wrong answers equal to a shortcut (drop_city / drop_second_filter = one filter ignored; rows_not_distinct = counted rows instead of customers); over_pct = answer too large.

| cell                      | twin   |   wrong |   over_pct |   =all_city_customers_pct |   =drop_city_pct |   =drop_second_filter_pct |   =rows_not_distinct_pct |
|:--------------------------|:-------|--------:|-----------:|--------------------------:|-----------------:|--------------------------:|-------------------------:|
| claude-haiku-5-5 | direct | high   |      91 |       67   |                      4.4  |              4.4 |                      4.4  |                     6.59 |
| claude-haiku-5-5 | direct | low    |      81 |       35.8 |                      1.23 |              0   |                      4.94 |                     3.7  |

## Warnings

- claude-haiku-5-5 | cot | B-swap-rev: ceiling (both twins > 95%) - uninformative
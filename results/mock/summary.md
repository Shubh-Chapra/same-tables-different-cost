# Phase 0 pilot - results

**Decision: NO-GO** - 1 model(s) pass the rule (gap >= 10 pts, McNemar p < 0.01) on Type A pairs: mock/sensitive.

## Paired accuracy (low-M twin vs high-M twin)
Gap = acc_low - acc_high in percentage points, 95% bootstrap CI over pairs. low_only / high_only = discordant pairs. Holm correction within pair type.

| model          | mode   | pair_type   |   pairs |   acc_low |   acc_high |   gap_pts |   ci_lo |   ci_hi |   low_only |   high_only |   mcnemar_p |   holm_p | passes   |
|:---------------|:-------|:------------|--------:|----------:|-----------:|----------:|--------:|--------:|-----------:|------------:|------------:|---------:|:---------|
| mock/flat      | cot    | A           |     200 |      61.5 |         59 |       2.5 |    -7.5 |    12.5 |         54 |          49 |    0.694    | 0.694    | False    |
| mock/flat      | direct | A           |     200 |      60   |         69 |      -9   |   -18.5 |     0   |         36 |          54 |    0.0725   | 0.145    | False    |
| mock/sensitive | cot    | A           |     200 |      69   |         29 |      40   |    32   |    48   |         91 |          11 |    7.97e-17 | 3.19e-16 | True     |
| mock/sensitive | direct | A           |     200 |      66   |         27 |      39   |    29.5 |    48.5 |         99 |          21 |    2.66e-13 | 7.99e-13 | True     |

![paired accuracy](paired_accuracy.png)

## Within-pair effect of M (conditional logit, Type A, all cells pooled)

Odds ratio of a correct answer per doubling of M_min: **0.79** (95% CI 0.74-0.85, p = 3.8e-12, 415 informative pair-cells).

## Effort and output health

| model          | mode   | pair_type   |   out_tok_low |   out_tok_high |   unparsed_pct |   truncated_pct |
|:---------------|:-------|:------------|--------------:|---------------:|---------------:|----------------:|
| mock/flat      | cot    | A           |             5 |              5 |              0 |               0 |
| mock/flat      | direct | A           |             5 |              5 |              0 |               0 |
| mock/sensitive | cot    | A           |             5 |              5 |              0 |               0 |
| mock/sensitive | direct | A           |             5 |              5 |              0 |               0 |

## Accuracy by query template (%)

| cell                    | pair_type   | template       |   high |   low |
|:------------------------|:------------|:---------------|-------:|------:|
| mock/flat | cot         | A           | count_distinct |   54.5 |  63.6 |
| mock/flat | cot         | A           | count_rows     |   59.6 |  61.2 |
| mock/flat | direct      | A           | count_distinct |   54.5 |  45.5 |
| mock/flat | direct      | A           | count_rows     |   70.8 |  61.8 |
| mock/sensitive | cot    | A           | count_distinct |   36.4 |  77.3 |
| mock/sensitive | cot    | A           | count_rows     |   28.1 |  68   |
| mock/sensitive | direct | A           | count_distinct |   22.7 |  59.1 |
| mock/sensitive | direct | A           | count_rows     |   27.5 |  66.9 |

## What wrong answers look like
Share of wrong answers equal to a shortcut (drop_city / drop_second_filter = one filter ignored; rows_not_distinct = counted rows instead of customers); over_pct = answer too large.

| cell                    | twin   |   wrong |   over_pct |   =all_city_customers_pct |   =drop_city_pct |   =drop_second_filter_pct |   =rows_not_distinct_pct |
|:------------------------|:-------|--------:|-----------:|--------------------------:|-----------------:|--------------------------:|-------------------------:|
| mock/flat | cot         | high   |      82 |       52.4 |                      2.44 |              0   |                      2.44 |                     2.44 |
| mock/flat | cot         | low    |      77 |       61   |                      2.6  |             15.6 |                     14.3  |                     1.3  |
| mock/flat | direct      | high   |      62 |       61.3 |                      3.23 |              0   |                      3.23 |                     1.61 |
| mock/flat | direct      | low    |      80 |       50   |                      3.75 |              7.5 |                     12.5  |                     2.5  |
| mock/sensitive | cot    | high   |     142 |       58.5 |                      2.11 |              0   |                      2.11 |                     2.82 |
| mock/sensitive | cot    | low    |      62 |       50   |                      1.61 |             11.3 |                     14.5  |                     1.61 |
| mock/sensitive | direct | high   |     146 |       54.1 |                      1.37 |              0   |                      1.37 |                     2.05 |
| mock/sensitive | direct | low    |      68 |       64.7 |                      4.41 |             23.5 |                     22.1  |                     2.94 |

## Warnings

- none
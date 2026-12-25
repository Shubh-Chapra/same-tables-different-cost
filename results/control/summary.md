# Phase 0 pilot - results

**Decision: NO-GO** - 0 model(s) pass the rule (gap >= 10 pts, McNemar p < 0.01) on Type A pairs: none.

## Paired accuracy (low-M twin vs high-M twin)
Gap = acc_low - acc_high in percentage points, 95% bootstrap CI over pairs. low_only / high_only = discordant pairs. Holm correction within pair type.

| model                         | mode   | pair_type          |   pairs |   acc_low |   acc_high |   gap_pts |   ci_lo |   ci_hi |   low_only |   high_only |   mcnemar_p |   holm_p | passes   |
|:------------------------------|:-------|:-------------------|--------:|----------:|-----------:|----------:|--------:|--------:|-----------:|------------:|------------:|---------:|:---------|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-pushdown-control |     100 |        52 |         31 |        21 |       8 |      34 |         35 |          14 |    0.0038   | 0.0114   | True     |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-pushdown-control |     100 |        11 |          9 |         2 |      -6 |      10 |          9 |           7 |    0.804    | 1        | False    |
| Qwen/Qwen3-32B                | cot    | A-pushdown-control |     100 |        94 |         71 |        23 |      13 |      33 |         28 |           5 |    6.62e-05 | 0.000265 | True     |
| Qwen/Qwen3-32B                | direct | A-pushdown-control |     100 |         3 |          2 |         1 |      -2 |       5 |          2 |           1 |    1        | 1        | False    |

![paired accuracy](paired_accuracy.png)

## Within-pair effect of M (conditional logit, Type A, all cells pooled)

_not enough discordant pairs_

## Effort and output health

| model                         | mode   | pair_type          |   out_tok_low |   out_tok_high |   unparsed_pct |   truncated_pct |
|:------------------------------|:-------|:-------------------|--------------:|---------------:|---------------:|----------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-pushdown-control |    422        |       1.37e+03 |              0 |               0 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-pushdown-control |      6.38     |       6.41     |              0 |               0 |
| Qwen/Qwen3-32B                | cot    | A-pushdown-control |      4.04e+03 |       5.88e+03 |              0 |               0 |
| Qwen/Qwen3-32B                | direct | A-pushdown-control |      6.72     |       6.73     |              0 |               0 |

## Accuracy by query template (%)

| cell                                   | pair_type          | template       |   high |    low |
|:---------------------------------------|:-------------------|:---------------|-------:|-------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-pushdown-control | count_distinct |  50    |  76.9  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-pushdown-control | count_rows     |  24.3  |  43.2  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-pushdown-control | count_distinct |  15.4  |  15.4  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A-pushdown-control | count_rows     |   6.76 |   9.46 |
| Qwen/Qwen3-32B | cot                   | A-pushdown-control | count_distinct |  84.6  | 100    |
| Qwen/Qwen3-32B | cot                   | A-pushdown-control | count_rows     |  66.2  |  91.9  |
| Qwen/Qwen3-32B | direct                | A-pushdown-control | count_distinct |   7.69 |  11.5  |
| Qwen/Qwen3-32B | direct                | A-pushdown-control | count_rows     |   0    |   0    |

## What wrong answers look like
Share of wrong answers equal to a shortcut (drop_city / drop_second_filter = one filter ignored; rows_not_distinct = counted rows instead of customers); over_pct = answer too large.

| cell                                   | twin   |   wrong |   over_pct |   =all_city_customers_pct |   =drop_city_pct |   =drop_second_filter_pct |   =rows_not_distinct_pct |
|:---------------------------------------|:-------|--------:|-----------:|--------------------------:|-----------------:|--------------------------:|-------------------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | high   |      69 |       72.5 |                      4.35 |                0 |                      4.35 |                     5.8  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | low    |      48 |       87.5 |                      2.08 |                0 |                     16.7  |                     6.25 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | high   |      91 |       95.6 |                     15.4  |                0 |                     15.4  |                    15.4  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | low    |      89 |       97.8 |                     20.2  |                0 |                     22.5  |                    13.5  |
| Qwen/Qwen3-32B | cot                   | high   |      29 |       89.7 |                      3.45 |                0 |                      3.45 |                     6.9  |
| Qwen/Qwen3-32B | cot                   | low    |       6 |       66.7 |                    nan    |                0 |                      0    |                   nan    |
| Qwen/Qwen3-32B | direct                | high   |      98 |       99   |                     12.2  |                0 |                     12.2  |                     8.16 |
| Qwen/Qwen3-32B | direct                | low    |      97 |       99   |                     15.5  |                0 |                     16.5  |                    12.4  |

## Warnings

- none
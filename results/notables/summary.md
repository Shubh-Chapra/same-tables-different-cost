# Results

**Decision: n/a** - the GO rule applies to the main Type A pilot with full prompts; this run is a control or another pair family.

## Paired accuracy (low-M twin vs high-M twin)
Gap = acc_low - acc_high in percentage points, 95% bootstrap CI over pairs. low_only / high_only = discordant pairs. Holm correction within pair type. `split` breaks A-balanced pairs down by which side was the selective one in the low twin.

| model                         | mode   | pair_type   | split   |   pairs |   acc_low |   acc_high |   gap_pts |   ci_lo |   ci_hi |   low_only |   high_only |   mcnemar_p |   holm_p | passes   |
|:------------------------------|:-------|:------------|:--------|--------:|----------:|-----------:|----------:|--------:|--------:|-----------:|------------:|------------:|---------:|:---------|
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A           | all     |     100 |         0 |          0 |         0 |       0 |       0 |          0 |           0 |      1      |    1     | False    |
| Qwen/Qwen3-32B                | direct | A           | all     |     100 |         0 |          0 |         0 |       0 |       0 |          0 |           0 |      1      |    1     | False    |
| microsoft/Phi-4-reasoning     | direct | A           | all     |     100 |         6 |          1 |         5 |       1 |      10 |          5 |           0 |      0.0625 |    0.188 | False    |

![paired accuracy](paired_accuracy.png)

## Within-pair effect (conditional logit, all cells pooled)

- **A** (per doubling of M_min): not enough discordant pairs

## Accuracy against a constant guess

A model that reads the data should beat the best constant guess; the most common answer shows whether it mostly repeats one number.

| cell                                   |   n |   accuracy_pct |   constant_guess_pct |   most_common_answer |   its_share_pct |
|:---------------------------------------|----:|---------------:|---------------------:|---------------------:|----------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | 200 |            0   |                   25 |                    0 |           100   |
| Qwen/Qwen3-32B | direct                | 200 |            0   |                   25 |                    0 |           100   |
| microsoft/Phi-4-reasoning | direct     | 200 |            3.5 |                   25 |                    0 |            84.5 |

## Effort and output health

| model                         | mode   | pair_type   | split   |   out_tok_low |   out_tok_high |   unparsed_pct |   truncated_pct |
|:------------------------------|:-------|:------------|:--------|--------------:|---------------:|---------------:|----------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A           | all     |             6 |              6 |              0 |               0 |
| Qwen/Qwen3-32B                | direct | A           | all     |             6 |              6 |              0 |               0 |
| microsoft/Phi-4-reasoning     | direct | A           | all     |           804 |            775 |              0 |               0 |

## Accuracy by query template (%)

| cell                                   | pair_type   | template       |   high |   low |
|:---------------------------------------|:------------|:---------------|-------:|------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A           | count_distinct |    0   |   0   |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A           | count_rows     |    0   |   0   |
| Qwen/Qwen3-32B | direct                | A           | count_distinct |    0   |   0   |
| Qwen/Qwen3-32B | direct                | A           | count_rows     |    0   |   0   |
| microsoft/Phi-4-reasoning | direct     | A           | count_distinct |   11.1 |  33.3 |
| microsoft/Phi-4-reasoning | direct     | A           | count_rows     |    0   |   3.3 |

## What wrong answers look like
Share of wrong answers equal to a shortcut (drop_city / drop_second_filter = one filter ignored; rows_not_distinct = counted rows instead of customers); over_pct = answer too large.

| cell                                   | twin   |   wrong |   over_pct |   =all_city_customers_pct |   =drop_city_pct |   =drop_second_filter_pct |   =rows_not_distinct_pct |
|:---------------------------------------|:-------|--------:|-----------:|--------------------------:|-----------------:|--------------------------:|-------------------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | high   |     100 |       0    |                         0 |             0    |                         0 |                     0    |
| Qwen/Qwen2.5-72B-Instruct-AWQ | direct | low    |     100 |       0    |                         0 |             0    |                         0 |                     0    |
| Qwen/Qwen3-32B | direct                | high   |     100 |       0    |                         0 |             0    |                         0 |                     0    |
| Qwen/Qwen3-32B | direct                | low    |     100 |       0    |                         0 |             0    |                         0 |                     0    |
| microsoft/Phi-4-reasoning | direct     | high   |      99 |       6.06 |                         0 |             0    |                         0 |                     1.01 |
| microsoft/Phi-4-reasoning | direct     | low    |      94 |      10.6  |                         0 |             2.13 |                         0 |                     0    |

## Warnings

- Qwen/Qwen2.5-72B-Instruct-AWQ | direct | A: floor (both twins < 20%) - uninformative
- Qwen/Qwen3-32B | direct | A: floor (both twins < 20%) - uninformative
- microsoft/Phi-4-reasoning | direct | A: floor (both twins < 20%) - uninformative
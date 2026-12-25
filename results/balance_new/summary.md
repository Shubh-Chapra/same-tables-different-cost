# Results

**Decision: n/a** - the GO rule applies to the main Type A pilot with full prompts; this run is a control or another pair family.

## Paired accuracy (low-M twin vs high-M twin)
Gap = acc_low - acc_high in percentage points, 95% bootstrap CI over pairs. low_only / high_only = discordant pairs. Holm correction within pair type. `split` breaks A-balanced pairs down by which side was the selective one in the low twin.

| model                                   | mode   | pair_type   | split           |   pairs |   acc_low |   acc_high |   gap_pts |   ci_lo |   ci_hi |   low_only |   high_only |   mcnemar_p |   holm_p | passes   |
|:----------------------------------------|:-------|:------------|:----------------|--------:|----------:|-----------:|----------:|--------:|--------:|-----------:|------------:|------------:|---------:|:---------|
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | cot    | A-balanced  | all             |     150 |     50    |      47.3  |      2.67 |   -8    |   12.7  |         33 |          29 |    0.704    | 1        | False    |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | cot    | A-balanced  | small=customers |      72 |     63.9  |      48.6  |     15.3  |    0    |   29.2  |         20 |           9 |    0.0614   | 0.737    | False    |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | cot    | A-balanced  | small=products  |      78 |     37.2  |      46.2  |     -8.97 |  -23.1  |    5.13 |         13 |          20 |    0.296    | 1        | False    |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | cot    | B-swap      | all             |     150 |     61.3  |      32    |     29.3  |   19.3  |   38.7  |         56 |          12 |    6.21e-08 | 2.48e-07 | True     |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | direct | A-balanced  | all             |     150 |     10.7  |       7.33 |      3.33 |   -2.67 |   10    |         14 |           9 |    0.405    | 1        | False    |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | direct | A-balanced  | small=customers |      72 |      8.33 |       9.72 |     -1.39 |  -11.1  |    8.33 |          6 |           7 |    1        | 1        | False    |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | direct | A-balanced  | small=products  |      78 |     12.8  |       5.13 |      7.69 |    0    |   15.4  |          8 |           2 |    0.109    | 1        | False    |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | direct | B-swap      | all             |     150 |      8.67 |      10    |     -1.33 |   -7.33 |    4.67 |         10 |          12 |    0.832    | 0.832    | False    |
| casperhansen/llama-3.3-70b-instruct-awq | cot    | A-balanced  | all             |     150 |     62.7  |      54    |      8.67 |   -1.33 |   18.7  |         37 |          24 |    0.124    | 1        | False    |
| casperhansen/llama-3.3-70b-instruct-awq | cot    | A-balanced  | small=customers |      72 |     73.6  |      59.7  |     13.9  |    0    |   27.8  |         18 |           8 |    0.0755   | 0.831    | False    |
| casperhansen/llama-3.3-70b-instruct-awq | cot    | A-balanced  | small=products  |      78 |     52.6  |      48.7  |      3.85 |  -11.5  |   19.2  |         19 |          16 |    0.736    | 1        | False    |
| casperhansen/llama-3.3-70b-instruct-awq | cot    | B-swap      | all             |     150 |     73.3  |      58.7  |     14.7  |    4.67 |   24.7  |         42 |          20 |    0.00715  | 0.0143   | True     |
| casperhansen/llama-3.3-70b-instruct-awq | direct | A-balanced  | all             |     150 |      6    |       3.33 |      2.67 |   -2    |    7.33 |          9 |           5 |    0.424    | 1        | False    |
| casperhansen/llama-3.3-70b-instruct-awq | direct | A-balanced  | small=customers |      72 |      2.78 |       4.17 |     -1.39 |   -6.94 |    4.17 |          2 |           3 |    1        | 1        | False    |
| casperhansen/llama-3.3-70b-instruct-awq | direct | A-balanced  | small=products  |      78 |      8.97 |       2.56 |      6.41 |   -1.28 |   14.1  |          7 |           2 |    0.18     | 1        | False    |
| casperhansen/llama-3.3-70b-instruct-awq | direct | B-swap      | all             |     150 |      3.33 |      16    |    -12.7  |  -18.7  |   -6.67 |          3 |          22 |    0.000157 | 0.00047  | False    |

![paired accuracy](paired_accuracy.png)

## Within-pair effect (conditional logit, all cells pooled)

- **A-balanced** (per doubling of M_min): odds ratio **0.87** (95% CI 0.77-0.98, p = 0.028, 160 informative pair-cells); resampling whole pairs: 95% CI 0.78-0.97, p = 0.005 (200 resamples)
- **B-swap** (per doubling of M_surface): odds ratio **0.83** (95% CI 0.75-0.92, p = 0.00038, 177 informative pair-cells); resampling whole pairs: 95% CI 0.75-0.91, p = 0.005 (200 resamples)

## Accuracy against a constant guess

A model that reads the data should beat the best constant guess; the most common answer shows whether it mostly repeats one number.

| cell                                             |   n |   accuracy_pct |   constant_guess_pct |   most_common_answer |   its_share_pct |
|:-------------------------------------------------|----:|---------------:|---------------------:|---------------------:|----------------:|
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | cot    | 600 |          47.7  |                 25.3 |                    2 |            28.7 |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | direct | 600 |           9.17 |                 25.3 |                    8 |            15.8 |
| casperhansen/llama-3.3-70b-instruct-awq | cot    | 600 |          62.2  |                 25.3 |                    2 |            28.9 |
| casperhansen/llama-3.3-70b-instruct-awq | direct | 600 |           7.17 |                 25.3 |                    4 |            17.5 |

## Effort and output health

| model                                   | mode   | pair_type   | split           |   out_tok_low |   out_tok_high |   unparsed_pct |   truncated_pct |
|:----------------------------------------|:-------|:------------|:----------------|--------------:|---------------:|---------------:|----------------:|
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | cot    | A-balanced  | all             |        840    |       1.04e+03 |          0.333 |           0.333 |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | cot    | A-balanced  | small=customers |        793    |     973        |          0     |           0     |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | cot    | A-balanced  | small=products  |        884    |       1.1e+03  |          0.641 |           0.641 |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | cot    | B-swap      | all             |        763    |       1.05e+03 |          2     |           2     |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | direct | A-balanced  | all             |          6.09 |       6.17     |          0     |           0     |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | direct | A-balanced  | small=customers |          6.15 |       6.19     |          0     |           0     |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | direct | A-balanced  | small=products  |          6.03 |       6.15     |          0     |           0     |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | direct | B-swap      | all             |          6.21 |       6.07     |          0     |           0     |
| casperhansen/llama-3.3-70b-instruct-awq | cot    | A-balanced  | all             |        722    |       1.08e+03 |          0.333 |           0.333 |
| casperhansen/llama-3.3-70b-instruct-awq | cot    | A-balanced  | small=customers |        720    |       1.04e+03 |          0     |           0     |
| casperhansen/llama-3.3-70b-instruct-awq | cot    | A-balanced  | small=products  |        724    |       1.11e+03 |          0.641 |           0.641 |
| casperhansen/llama-3.3-70b-instruct-awq | cot    | B-swap      | all             |        637    |     728        |          0.333 |           0.333 |
| casperhansen/llama-3.3-70b-instruct-awq | direct | A-balanced  | all             |          6    |       6        |          0     |           0     |
| casperhansen/llama-3.3-70b-instruct-awq | direct | A-balanced  | small=customers |          6    |       6        |          0     |           0     |
| casperhansen/llama-3.3-70b-instruct-awq | direct | A-balanced  | small=products  |          6    |       6        |          0     |           0     |
| casperhansen/llama-3.3-70b-instruct-awq | direct | B-swap      | all             |          6    |       6        |          0     |           0     |

## Accuracy by query template (%)

| cell                                             | pair_type   | template       |   high |   low |
|:-------------------------------------------------|:------------|:---------------|-------:|------:|
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | cot    | A-balanced  | count_distinct |  65.7  | 62.9  |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | cot    | A-balanced  | count_rows     |  41.7  | 46.1  |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | cot    | B-swap      | count_distinct |  40    | 70    |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | cot    | B-swap      | count_rows     |  26.7  | 55.6  |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | direct | A-balanced  | count_distinct |  14.3  | 20    |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | direct | A-balanced  | count_rows     |   5.22 |  7.83 |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | direct | B-swap      | count_distinct |  18.3  | 13.3  |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | direct | B-swap      | count_rows     |   4.44 |  5.56 |
| casperhansen/llama-3.3-70b-instruct-awq | cot    | A-balanced  | count_distinct |  60    | 65.7  |
| casperhansen/llama-3.3-70b-instruct-awq | cot    | A-balanced  | count_rows     |  52.2  | 61.7  |
| casperhansen/llama-3.3-70b-instruct-awq | cot    | B-swap      | count_distinct |  63.3  | 80    |
| casperhansen/llama-3.3-70b-instruct-awq | cot    | B-swap      | count_rows     |  55.6  | 68.9  |
| casperhansen/llama-3.3-70b-instruct-awq | direct | A-balanced  | count_distinct |  11.4  | 11.4  |
| casperhansen/llama-3.3-70b-instruct-awq | direct | A-balanced  | count_rows     |   0.87 |  4.35 |
| casperhansen/llama-3.3-70b-instruct-awq | direct | B-swap      | count_distinct |  26.7  |  8.33 |
| casperhansen/llama-3.3-70b-instruct-awq | direct | B-swap      | count_rows     |   8.89 |  0    |

## What wrong answers look like
Share of wrong answers equal to a shortcut (drop_city / drop_second_filter = one filter ignored; rows_not_distinct = counted rows instead of customers); over_pct = answer too large.

| cell                                             | twin   |   wrong |   over_pct |   =all_city_customers_pct |   =drop_city_pct |   =drop_second_filter_pct |   =rows_not_distinct_pct |
|:-------------------------------------------------|:-------|--------:|-----------:|--------------------------:|-----------------:|--------------------------:|-------------------------:|
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | cot    | high   |     174 |       20.7 |                      3.45 |            1.15  |                      3.45 |                     2.87 |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | cot    | low    |     133 |       24.1 |                      3.76 |            1.5   |                      3.76 |                     3.01 |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | direct | high   |     274 |       79.9 |                     13.1  |            4.38  |                     13.1  |                     9.85 |
| RedHatAI/gemma-3-27b-it-quantized.w4a16 | direct | low    |     271 |       88.6 |                     15.1  |            4.06  |                     21.4  |                     7.01 |
| casperhansen/llama-3.3-70b-instruct-awq | cot    | high   |     129 |       38   |                      0    |            0.775 |                      0    |                     1.55 |
| casperhansen/llama-3.3-70b-instruct-awq | cot    | low    |      96 |       50   |                      1.04 |            0     |                      1.04 |                     3.12 |
| casperhansen/llama-3.3-70b-instruct-awq | direct | high   |     271 |       90.8 |                     10.3  |            2.21  |                     10.3  |                     7.38 |
| casperhansen/llama-3.3-70b-instruct-awq | direct | low    |     286 |       94.1 |                     17.5  |            1.75  |                     19.9  |                    12.6  |

## Warnings

- RedHatAI/gemma-3-27b-it-quantized.w4a16 | direct | A-balanced: floor (both twins < 20%) - uninformative
- RedHatAI/gemma-3-27b-it-quantized.w4a16 | direct | B-swap: floor (both twins < 20%) - uninformative
- casperhansen/llama-3.3-70b-instruct-awq | direct | A-balanced: floor (both twins < 20%) - uninformative
- casperhansen/llama-3.3-70b-instruct-awq | direct | B-swap: floor (both twins < 20%) - uninformative
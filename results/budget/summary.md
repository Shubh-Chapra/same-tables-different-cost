# Results

**Decision: n/a** - the GO rule applies to the main Type A pilot with full prompts; this run is a control or another pair family.

## Paired accuracy (low-M twin vs high-M twin)
Gap = acc_low - acc_high in percentage points, 95% bootstrap CI over pairs. low_only / high_only = discordant pairs. Holm correction within pair type. `split` breaks A-balanced pairs down by which side was the selective one in the low twin.

| model                     | mode   | pair_type   | split           |   pairs |   acc_low |   acc_high |   gap_pts |   ci_lo |   ci_hi |   low_only |   high_only |   mcnemar_p |   holm_p | passes   |
|:--------------------------|:-------|:------------|:----------------|--------:|----------:|-----------:|----------:|--------:|--------:|-----------:|------------:|------------:|---------:|:---------|
| Qwen/Qwen3-32B-AWQ        | b1000  | A-balanced  | all             |     150 |     19.3  |      13.3  |     6     |   0     |   12    |         16 |           7 |    0.0931   |  1       | False    |
| Qwen/Qwen3-32B-AWQ        | b1000  | A-balanced  | small=customers |      72 |     20.8  |      16.7  |     4.17  |  -4.17  |   13.9  |          7 |           4 |    0.549    |  1       | False    |
| Qwen/Qwen3-32B-AWQ        | b1000  | A-balanced  | small=products  |      78 |     17.9  |      10.3  |     7.69  |   0     |   16.7  |          9 |           3 |    0.146    |  1       | False    |
| Qwen/Qwen3-32B-AWQ        | b1000  | B-swap      | all             |     150 |     16.7  |      18    |    -1.33  |  -9.33  |    6.67 |         17 |          19 |    0.868    |  0.868   | False    |
| Qwen/Qwen3-32B-AWQ        | b2000  | A-balanced  | all             |     150 |     45.3  |      26.7  |    18.7   |   8     |   29.3  |         50 |          22 |    0.00129  |  0.0388  | True     |
| Qwen/Qwen3-32B-AWQ        | b2000  | A-balanced  | small=customers |      72 |     56.9  |      30.6  |    26.4   |   9.72  |   41.7  |         30 |          11 |    0.00432  |  0.117   | True     |
| Qwen/Qwen3-32B-AWQ        | b2000  | A-balanced  | small=products  |      78 |     34.6  |      23.1  |    11.5   |  -2.56  |   25.6  |         20 |          11 |    0.15     |  1       | False    |
| Qwen/Qwen3-32B-AWQ        | b2000  | B-swap      | all             |     150 |     57.3  |      36    |    21.3   |  10.7   |   32    |         52 |          20 |    0.000208 |  0.00208 | True     |
| Qwen/Qwen3-32B-AWQ        | b3000  | A-balanced  | all             |     150 |     72    |      59.3  |    12.7   |   2     |   23.3  |         45 |          26 |    0.0319   |  0.798   | False    |
| Qwen/Qwen3-32B-AWQ        | b3000  | A-balanced  | small=customers |      72 |     80.6  |      55.6  |    25     |   9.72  |   40.3  |         27 |           9 |    0.00393  |  0.11    | True     |
| Qwen/Qwen3-32B-AWQ        | b3000  | A-balanced  | small=products  |      78 |     64.1  |      62.8  |     1.28  | -14.1   |   15.4  |         18 |          17 |    1        |  1       | False    |
| Qwen/Qwen3-32B-AWQ        | b3000  | B-swap      | all             |     150 |     80    |      66.7  |    13.3   |   2.67  |   24    |         43 |          23 |    0.0187   |  0.131   | False    |
| Qwen/Qwen3-32B-AWQ        | b4000  | A-balanced  | all             |     150 |     85.3  |      70    |    15.3   |   6     |   24.7  |         39 |          16 |    0.00267  |  0.0774  | True     |
| Qwen/Qwen3-32B-AWQ        | b4000  | A-balanced  | small=customers |      72 |     88.9  |      80.6  |     8.33  |  -2.78  |   19.4  |         12 |           6 |    0.238    |  1       | False    |
| Qwen/Qwen3-32B-AWQ        | b4000  | A-balanced  | small=products  |      78 |     82.1  |      60.3  |    21.8   |   6.41  |   35.9  |         27 |          10 |    0.00763  |  0.198   | True     |
| Qwen/Qwen3-32B-AWQ        | b4000  | B-swap      | all             |     150 |     88    |      80.7  |     7.33  |  -0.667 |   15.3  |         26 |          15 |    0.117    |  0.352   | False    |
| Qwen/Qwen3-32B-AWQ        | b500   | A-balanced  | all             |     150 |      4.67 |       7.33 |    -2.67  |  -6.67  |    1.33 |          3 |           7 |    0.344    |  1       | False    |
| Qwen/Qwen3-32B-AWQ        | b500   | A-balanced  | small=customers |      72 |      4.17 |       6.94 |    -2.78  |  -8.33  |    2.78 |          1 |           3 |    0.625    |  1       | False    |
| Qwen/Qwen3-32B-AWQ        | b500   | A-balanced  | small=products  |      78 |      5.13 |       7.69 |    -2.56  |  -8.97  |    3.85 |          2 |           4 |    0.688    |  1       | False    |
| Qwen/Qwen3-32B-AWQ        | b500   | B-swap      | all             |     150 |      5.33 |      14    |    -8.67  | -14.7   |   -2.67 |          4 |          17 |    0.0072   |  0.0576  | False    |
| microsoft/Phi-4-reasoning | b1000  | A-balanced  | all             |     150 |     19.3  |      17.3  |     2     |  -6.67  |   10.7  |         24 |          21 |    0.766    |  1       | False    |
| microsoft/Phi-4-reasoning | b1000  | A-balanced  | small=customers |      72 |     27.8  |      19.4  |     8.33  |  -5.56  |   20.8  |         15 |           9 |    0.307    |  1       | False    |
| microsoft/Phi-4-reasoning | b1000  | A-balanced  | small=products  |      78 |     11.5  |      15.4  |    -3.85  | -15.4   |    7.69 |          9 |          12 |    0.664    |  1       | False    |
| microsoft/Phi-4-reasoning | b1000  | B-swap      | all             |     150 |     34.7  |      24.7  |    10     |   0     |   19.3  |         35 |          20 |    0.0581   |  0.311   | False    |
| microsoft/Phi-4-reasoning | b2000  | A-balanced  | all             |     150 |     36    |      34    |     2     |  -8     |   12    |         29 |          26 |    0.788    |  1       | False    |
| microsoft/Phi-4-reasoning | b2000  | A-balanced  | small=customers |      72 |     47.2  |      40.3  |     6.94  |  -8.33  |   22.2  |         18 |          13 |    0.473    |  1       | False    |
| microsoft/Phi-4-reasoning | b2000  | A-balanced  | small=products  |      78 |     25.6  |      28.2  |    -2.56  | -15.4   |   10.3  |         11 |          13 |    0.839    |  1       | False    |
| microsoft/Phi-4-reasoning | b2000  | B-swap      | all             |     150 |     52    |      33.3  |    18.7   |   8     |   28.7  |         48 |          20 |    0.000914 |  0.00823 | True     |
| microsoft/Phi-4-reasoning | b3000  | A-balanced  | all             |     150 |     68    |      64.7  |     3.33  |  -8     |   14    |         37 |          32 |    0.63     |  1       | False    |
| microsoft/Phi-4-reasoning | b3000  | A-balanced  | small=customers |      72 |     73.6  |      66.7  |     6.94  |  -8.33  |   22.2  |         19 |          14 |    0.487    |  1       | False    |
| microsoft/Phi-4-reasoning | b3000  | A-balanced  | small=products  |      78 |     62.8  |      62.8  |     0     | -15.4   |   15.4  |         18 |          18 |    1        |  1       | False    |
| microsoft/Phi-4-reasoning | b3000  | B-swap      | all             |     150 |     78    |      67.3  |    10.7   |   0.667 |   20.7  |         38 |          22 |    0.0519   |  0.311   | False    |
| microsoft/Phi-4-reasoning | b4000  | A-balanced  | all             |     150 |     90    |      86    |     4     |  -2.67  |   11.3  |         18 |          12 |    0.362    |  1       | False    |
| microsoft/Phi-4-reasoning | b4000  | A-balanced  | small=customers |      72 |     91.7  |      87.5  |     4.17  |  -6.94  |   15.3  |          9 |           6 |    0.607    |  1       | False    |
| microsoft/Phi-4-reasoning | b4000  | A-balanced  | small=products  |      78 |     88.5  |      84.6  |     3.85  |  -6.41  |   14.1  |          9 |           6 |    0.607    |  1       | False    |
| microsoft/Phi-4-reasoning | b4000  | B-swap      | all             |     150 |     92    |      84.7  |     7.33  |   0     |   14.7  |         21 |          10 |    0.0708   |  0.311   | False    |
| microsoft/Phi-4-reasoning | b500   | A-balanced  | all             |     150 |     10.7  |      11.3  |    -0.667 |  -7.33  |    6    |         12 |          13 |    1        |  1       | False    |
| microsoft/Phi-4-reasoning | b500   | A-balanced  | small=customers |      72 |     13.9  |      13.9  |     0     | -11.1   |   11.1  |          8 |           8 |    1        |  1       | False    |
| microsoft/Phi-4-reasoning | b500   | A-balanced  | small=products  |      78 |      7.69 |       8.97 |    -1.28  |  -8.97  |    6.41 |          4 |           5 |    1        |  1       | False    |
| microsoft/Phi-4-reasoning | b500   | B-swap      | all             |     150 |     11.3  |      16.7  |    -5.33  | -12     |    1.33 |         10 |          18 |    0.185    |  0.37    | False    |

![paired accuracy](paired_accuracy.png)

## Within-pair effect (conditional logit, all cells pooled)

- **A-balanced** (per doubling of M_min): odds ratio **0.85** (95% CI 0.79-0.91, p = 1.3e-05, 455 informative pair-cells); resampling whole pairs: 95% CI 0.78-0.93, p = 0.001 (1000 resamples)
- **B-swap** (per doubling of M_surface): odds ratio **0.85** (95% CI 0.80-0.91, p = 6.5e-07, 478 informative pair-cells); resampling whole pairs: 95% CI 0.80-0.91, p = 0.001 (1000 resamples)

## Accuracy against a constant guess

A model that reads the data should beat the best constant guess; the most common answer shows whether it mostly repeats one number.

| cell                              |   n |   accuracy_pct |   constant_guess_pct |   most_common_answer |   its_share_pct |
|:----------------------------------|----:|---------------:|---------------------:|---------------------:|----------------:|
| Qwen/Qwen3-32B-AWQ | b1000        | 600 |          16.8  |                 25.3 |                    3 |            25   |
| Qwen/Qwen3-32B-AWQ | b2000        | 600 |          41.3  |                 25.3 |                    3 |            24.7 |
| Qwen/Qwen3-32B-AWQ | b3000        | 600 |          69.5  |                 25.3 |                    3 |            24.9 |
| Qwen/Qwen3-32B-AWQ | b4000        | 600 |          81    |                 25.3 |                    2 |            25.5 |
| Qwen/Qwen3-32B-AWQ | b500         | 600 |           7.83 |                 25.3 |                    3 |            17.7 |
| microsoft/Phi-4-reasoning | b1000 | 600 |          24    |                 25.3 |                    2 |            21.7 |
| microsoft/Phi-4-reasoning | b2000 | 600 |          38.8  |                 25.3 |                    2 |            33.2 |
| microsoft/Phi-4-reasoning | b3000 | 600 |          69.5  |                 25.3 |                    2 |            28   |
| microsoft/Phi-4-reasoning | b4000 | 600 |          88.2  |                 25.3 |                    2 |            26.8 |
| microsoft/Phi-4-reasoning | b500  | 600 |          12.5  |                 25.3 |                    0 |            43.7 |

## Effort and output health

| model                     | mode   | pair_type   | split           |   out_tok_low |   out_tok_high |   unparsed_pct |   truncated_pct |
|:--------------------------|:-------|:------------|:----------------|--------------:|---------------:|---------------:|----------------:|
| Qwen/Qwen3-32B-AWQ        | b1000  | A-balanced  | all             |      1e+03    |       1e+03    |          0     |            99.7 |
| Qwen/Qwen3-32B-AWQ        | b1000  | A-balanced  | small=customers |      1e+03    |       1e+03    |          0     |            99.3 |
| Qwen/Qwen3-32B-AWQ        | b1000  | A-balanced  | small=products  |      1e+03    |       1e+03    |          0     |           100   |
| Qwen/Qwen3-32B-AWQ        | b1000  | B-swap      | all             |      1e+03    |       1e+03    |          0     |            99.7 |
| Qwen/Qwen3-32B-AWQ        | b2000  | A-balanced  | all             |      1.99e+03 |       2e+03    |          0     |            99   |
| Qwen/Qwen3-32B-AWQ        | b2000  | A-balanced  | small=customers |      1.98e+03 |       2e+03    |          0     |            98.6 |
| Qwen/Qwen3-32B-AWQ        | b2000  | A-balanced  | small=products  |      2e+03    |       2e+03    |          0     |            99.4 |
| Qwen/Qwen3-32B-AWQ        | b2000  | B-swap      | all             |      1.97e+03 |       1.99e+03 |          0     |            94.7 |
| Qwen/Qwen3-32B-AWQ        | b3000  | A-balanced  | all             |      2.94e+03 |       2.94e+03 |          0.333 |            91.7 |
| Qwen/Qwen3-32B-AWQ        | b3000  | A-balanced  | small=customers |      2.88e+03 |       2.91e+03 |          0.694 |            86.8 |
| Qwen/Qwen3-32B-AWQ        | b3000  | A-balanced  | small=products  |      3e+03    |       2.98e+03 |          0     |            96.2 |
| Qwen/Qwen3-32B-AWQ        | b3000  | B-swap      | all             |      2.82e+03 |       2.96e+03 |          0     |            80.3 |
| Qwen/Qwen3-32B-AWQ        | b4000  | A-balanced  | all             |      3.69e+03 |       3.76e+03 |          0     |            75.3 |
| Qwen/Qwen3-32B-AWQ        | b4000  | A-balanced  | small=customers |      3.58e+03 |       3.66e+03 |          0     |            70.8 |
| Qwen/Qwen3-32B-AWQ        | b4000  | A-balanced  | small=products  |      3.8e+03  |       3.86e+03 |          0     |            79.5 |
| Qwen/Qwen3-32B-AWQ        | b4000  | B-swap      | all             |      3.44e+03 |       3.77e+03 |          1     |            62.7 |
| Qwen/Qwen3-32B-AWQ        | b500   | A-balanced  | all             |    503        |     504        |          0     |           100   |
| Qwen/Qwen3-32B-AWQ        | b500   | A-balanced  | small=customers |    504        |     504        |          0     |           100   |
| Qwen/Qwen3-32B-AWQ        | b500   | A-balanced  | small=products  |    503        |     504        |          0     |           100   |
| Qwen/Qwen3-32B-AWQ        | b500   | B-swap      | all             |    504        |     503        |          0     |           100   |
| microsoft/Phi-4-reasoning | b1000  | A-balanced  | all             |      1.01e+03 |       1.01e+03 |          0     |           100   |
| microsoft/Phi-4-reasoning | b1000  | A-balanced  | small=customers |      1.01e+03 |       1.01e+03 |          0     |           100   |
| microsoft/Phi-4-reasoning | b1000  | A-balanced  | small=products  |      1.01e+03 |       1.01e+03 |          0     |           100   |
| microsoft/Phi-4-reasoning | b1000  | B-swap      | all             |      1.01e+03 |       1.01e+03 |          0     |           100   |
| microsoft/Phi-4-reasoning | b2000  | A-balanced  | all             |      2.01e+03 |       2.01e+03 |          0     |           100   |
| microsoft/Phi-4-reasoning | b2000  | A-balanced  | small=customers |      2.01e+03 |       2.01e+03 |          0     |           100   |
| microsoft/Phi-4-reasoning | b2000  | A-balanced  | small=products  |      2.01e+03 |       2.01e+03 |          0     |           100   |
| microsoft/Phi-4-reasoning | b2000  | B-swap      | all             |      2e+03    |       2.01e+03 |          0     |            96.7 |
| microsoft/Phi-4-reasoning | b3000  | A-balanced  | all             |      2.96e+03 |       3e+03    |          0.333 |            92.7 |
| microsoft/Phi-4-reasoning | b3000  | A-balanced  | small=customers |      2.9e+03  |       3e+03    |          0.694 |            86.1 |
| microsoft/Phi-4-reasoning | b3000  | A-balanced  | small=products  |      3.01e+03 |       3.01e+03 |          0     |            98.7 |
| microsoft/Phi-4-reasoning | b3000  | B-swap      | all             |      2.87e+03 |       3e+03    |          0     |            87.7 |
| microsoft/Phi-4-reasoning | b4000  | A-balanced  | all             |      3.77e+03 |       3.89e+03 |          0     |            76   |
| microsoft/Phi-4-reasoning | b4000  | A-balanced  | small=customers |      3.65e+03 |       3.87e+03 |          0     |            72.2 |
| microsoft/Phi-4-reasoning | b4000  | A-balanced  | small=products  |      3.88e+03 |       3.91e+03 |          0     |            79.5 |
| microsoft/Phi-4-reasoning | b4000  | B-swap      | all             |      3.58e+03 |       3.88e+03 |          0     |            68.3 |
| microsoft/Phi-4-reasoning | b500   | A-balanced  | all             |    512        |     512        |          0     |           100   |
| microsoft/Phi-4-reasoning | b500   | A-balanced  | small=customers |    512        |     512        |          0     |           100   |
| microsoft/Phi-4-reasoning | b500   | A-balanced  | small=products  |    512        |     512        |          0     |           100   |
| microsoft/Phi-4-reasoning | b500   | B-swap      | all             |    512        |     512        |          0     |           100   |

## Accuracy by query template (%)

| cell                              | pair_type   | template       |   high |   low |
|:----------------------------------|:------------|:---------------|-------:|------:|
| Qwen/Qwen3-32B-AWQ | b1000        | A-balanced  | count_distinct |  48.6  | 48.6  |
| Qwen/Qwen3-32B-AWQ | b1000        | A-balanced  | count_rows     |   2.61 | 10.4  |
| Qwen/Qwen3-32B-AWQ | b1000        | B-swap      | count_distinct |  36.7  | 35    |
| Qwen/Qwen3-32B-AWQ | b1000        | B-swap      | count_rows     |   5.56 |  4.44 |
| Qwen/Qwen3-32B-AWQ | b2000        | A-balanced  | count_distinct |  54.3  | 60    |
| Qwen/Qwen3-32B-AWQ | b2000        | A-balanced  | count_rows     |  18.3  | 40.9  |
| Qwen/Qwen3-32B-AWQ | b2000        | B-swap      | count_distinct |  50    | 83.3  |
| Qwen/Qwen3-32B-AWQ | b2000        | B-swap      | count_rows     |  26.7  | 40    |
| Qwen/Qwen3-32B-AWQ | b3000        | A-balanced  | count_distinct |  68.6  | 80    |
| Qwen/Qwen3-32B-AWQ | b3000        | A-balanced  | count_rows     |  56.5  | 69.6  |
| Qwen/Qwen3-32B-AWQ | b3000        | B-swap      | count_distinct |  71.7  | 88.3  |
| Qwen/Qwen3-32B-AWQ | b3000        | B-swap      | count_rows     |  63.3  | 74.4  |
| Qwen/Qwen3-32B-AWQ | b4000        | A-balanced  | count_distinct |  82.9  | 91.4  |
| Qwen/Qwen3-32B-AWQ | b4000        | A-balanced  | count_rows     |  66.1  | 83.5  |
| Qwen/Qwen3-32B-AWQ | b4000        | B-swap      | count_distinct |  81.7  | 91.7  |
| Qwen/Qwen3-32B-AWQ | b4000        | B-swap      | count_rows     |  80    | 85.6  |
| Qwen/Qwen3-32B-AWQ | b500         | A-balanced  | count_distinct |  28.6  | 17.1  |
| Qwen/Qwen3-32B-AWQ | b500         | A-balanced  | count_rows     |   0.87 |  0.87 |
| Qwen/Qwen3-32B-AWQ | b500         | B-swap      | count_distinct |  25    | 13.3  |
| Qwen/Qwen3-32B-AWQ | b500         | B-swap      | count_rows     |   6.67 |  0    |
| microsoft/Phi-4-reasoning | b1000 | A-balanced  | count_distinct |  48.6  | 42.9  |
| microsoft/Phi-4-reasoning | b1000 | A-balanced  | count_rows     |   7.83 | 12.2  |
| microsoft/Phi-4-reasoning | b1000 | B-swap      | count_distinct |  38.3  | 46.7  |
| microsoft/Phi-4-reasoning | b1000 | B-swap      | count_rows     |  15.6  | 26.7  |
| microsoft/Phi-4-reasoning | b2000 | A-balanced  | count_distinct |  57.1  | 60    |
| microsoft/Phi-4-reasoning | b2000 | A-balanced  | count_rows     |  27    | 28.7  |
| microsoft/Phi-4-reasoning | b2000 | B-swap      | count_distinct |  45    | 70    |
| microsoft/Phi-4-reasoning | b2000 | B-swap      | count_rows     |  25.6  | 40    |
| microsoft/Phi-4-reasoning | b3000 | A-balanced  | count_distinct |  77.1  | 71.4  |
| microsoft/Phi-4-reasoning | b3000 | A-balanced  | count_rows     |  60.9  | 67    |
| microsoft/Phi-4-reasoning | b3000 | B-swap      | count_distinct |  65    | 78.3  |
| microsoft/Phi-4-reasoning | b3000 | B-swap      | count_rows     |  68.9  | 77.8  |
| microsoft/Phi-4-reasoning | b4000 | A-balanced  | count_distinct |  85.7  | 80    |
| microsoft/Phi-4-reasoning | b4000 | A-balanced  | count_rows     |  86.1  | 93    |
| microsoft/Phi-4-reasoning | b4000 | B-swap      | count_distinct |  86.7  | 95    |
| microsoft/Phi-4-reasoning | b4000 | B-swap      | count_rows     |  83.3  | 90    |
| microsoft/Phi-4-reasoning | b500  | A-balanced  | count_distinct |  34.3  | 25.7  |
| microsoft/Phi-4-reasoning | b500  | A-balanced  | count_rows     |   4.35 |  6.09 |
| microsoft/Phi-4-reasoning | b500  | B-swap      | count_distinct |  36.7  | 23.3  |
| microsoft/Phi-4-reasoning | b500  | B-swap      | count_rows     |   3.33 |  3.33 |

## What wrong answers look like
Share of wrong answers equal to a shortcut (drop_city / drop_second_filter = one filter ignored; rows_not_distinct = counted rows instead of customers); over_pct = answer too large.

| cell                              | twin   |   wrong |   over_pct |   =all_city_customers_pct |   =drop_city_pct |   =drop_second_filter_pct |   =rows_not_distinct_pct |
|:----------------------------------|:-------|--------:|-----------:|--------------------------:|-----------------:|--------------------------:|-------------------------:|
| Qwen/Qwen3-32B-AWQ | b1000        | high   |     253 |       88.9 |                     1.19  |            3.95  |                     1.19  |                     5.93 |
| Qwen/Qwen3-32B-AWQ | b1000        | low    |     246 |       93.1 |                     5.69  |            3.25  |                     8.13  |                     8.54 |
| Qwen/Qwen3-32B-AWQ | b2000        | high   |     206 |       67   |                     1.94  |            0.971 |                     2.91  |                     3.88 |
| Qwen/Qwen3-32B-AWQ | b2000        | low    |     146 |       62.3 |                     2.74  |            2.05  |                     8.22  |                     5.48 |
| Qwen/Qwen3-32B-AWQ | b3000        | high   |     111 |       73.9 |                     1.8   |            2.7   |                     2.7   |                     6.31 |
| Qwen/Qwen3-32B-AWQ | b3000        | low    |      71 |       73.2 |                     2.82  |            0     |                     5.63  |                     5.63 |
| Qwen/Qwen3-32B-AWQ | b4000        | high   |      71 |       66.2 |                     0     |            0     |                     0     |                     5.63 |
| Qwen/Qwen3-32B-AWQ | b4000        | low    |      40 |       70   |                     7.5   |            2.5   |                    10     |                    10    |
| Qwen/Qwen3-32B-AWQ | b500         | high   |     268 |       97   |                     8.96  |            3.73  |                     8.96  |                     9.33 |
| Qwen/Qwen3-32B-AWQ | b500         | low    |     285 |       98.6 |                    15.4   |            3.86  |                    17.5   |                    12.6  |
| microsoft/Phi-4-reasoning | b1000 | high   |     237 |       55.3 |                     0     |            0.422 |                     0     |                     5.91 |
| microsoft/Phi-4-reasoning | b1000 | low    |     219 |       34.2 |                     0.913 |            1.37  |                     1.37  |                     2.74 |
| microsoft/Phi-4-reasoning | b2000 | high   |     199 |       19.6 |                     0.503 |            0     |                     0.503 |                     1.51 |
| microsoft/Phi-4-reasoning | b2000 | low    |     168 |       22.6 |                     0.595 |            0.595 |                     2.38  |                     3.57 |
| microsoft/Phi-4-reasoning | b3000 | high   |     101 |       22.8 |                     0.99  |            0     |                     0.99  |                     1.98 |
| microsoft/Phi-4-reasoning | b3000 | low    |      81 |       30.9 |                     2.47  |            1.23  |                     2.47  |                     6.17 |
| microsoft/Phi-4-reasoning | b4000 | high   |      44 |       27.3 |                     0     |            0     |                     2.27  |                     4.55 |
| microsoft/Phi-4-reasoning | b4000 | low    |      27 |       29.6 |                     3.7   |            0     |                     3.7   |                     7.41 |
| microsoft/Phi-4-reasoning | b500  | high   |     258 |       42.2 |                     5.43  |            0.388 |                     5.43  |                     6.59 |
| microsoft/Phi-4-reasoning | b500  | low    |     267 |       33.3 |                     5.24  |            0     |                     5.62  |                     6.37 |

## Warnings

- Qwen/Qwen3-32B-AWQ | b1000 | A-balanced: floor (both twins < 20%) - uninformative
- Qwen/Qwen3-32B-AWQ | b1000 | A-balanced: 100% truncated - raise max_tokens
- Qwen/Qwen3-32B-AWQ | b1000 | B-swap: floor (both twins < 20%) - uninformative
- Qwen/Qwen3-32B-AWQ | b1000 | B-swap: 100% truncated - raise max_tokens
- Qwen/Qwen3-32B-AWQ | b2000 | A-balanced: 99% truncated - raise max_tokens
- Qwen/Qwen3-32B-AWQ | b2000 | B-swap: 95% truncated - raise max_tokens
- Qwen/Qwen3-32B-AWQ | b3000 | A-balanced: 92% truncated - raise max_tokens
- Qwen/Qwen3-32B-AWQ | b3000 | B-swap: 80% truncated - raise max_tokens
- Qwen/Qwen3-32B-AWQ | b4000 | A-balanced: 75% truncated - raise max_tokens
- Qwen/Qwen3-32B-AWQ | b4000 | B-swap: 63% truncated - raise max_tokens
- Qwen/Qwen3-32B-AWQ | b500 | A-balanced: floor (both twins < 20%) - uninformative
- Qwen/Qwen3-32B-AWQ | b500 | A-balanced: 100% truncated - raise max_tokens
- Qwen/Qwen3-32B-AWQ | b500 | B-swap: floor (both twins < 20%) - uninformative
- Qwen/Qwen3-32B-AWQ | b500 | B-swap: 100% truncated - raise max_tokens
- microsoft/Phi-4-reasoning | b1000 | A-balanced: floor (both twins < 20%) - uninformative
- microsoft/Phi-4-reasoning | b1000 | A-balanced: 100% truncated - raise max_tokens
- microsoft/Phi-4-reasoning | b1000 | B-swap: 100% truncated - raise max_tokens
- microsoft/Phi-4-reasoning | b2000 | A-balanced: 100% truncated - raise max_tokens
- microsoft/Phi-4-reasoning | b2000 | B-swap: 97% truncated - raise max_tokens
- microsoft/Phi-4-reasoning | b3000 | A-balanced: 93% truncated - raise max_tokens
- microsoft/Phi-4-reasoning | b3000 | B-swap: 88% truncated - raise max_tokens
- microsoft/Phi-4-reasoning | b4000 | A-balanced: 76% truncated - raise max_tokens
- microsoft/Phi-4-reasoning | b4000 | B-swap: 68% truncated - raise max_tokens
- microsoft/Phi-4-reasoning | b500 | A-balanced: floor (both twins < 20%) - uninformative
- microsoft/Phi-4-reasoning | b500 | A-balanced: 100% truncated - raise max_tokens
- microsoft/Phi-4-reasoning | b500 | B-swap: floor (both twins < 20%) - uninformative
- microsoft/Phi-4-reasoning | b500 | B-swap: 100% truncated - raise max_tokens
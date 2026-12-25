# Pooled within-pair effects

Conditional logit of correctness on log2(metric), grouped by (model, mode, pair); OR < 1 means larger intermediate state, lower accuracy. pair_ci/pair_p resample whole pairs.

| set                  | models                                 | pair_type   | metric    |   OR_per_doubling |   ci_lo |   ci_hi |        p |   pair_ci_lo |   pair_ci_hi |   pair_p |   informative | modes               |
|:---------------------|:---------------------------------------|:------------|:----------|------------------:|--------:|--------:|---------:|-------------:|-------------:|---------:|--------------:|:--------------------|
| near-miss (shop)     | pilot models (72B, Qwen3-32B, Phi-4-r) | A-balanced  | M_min     |             0.801 |   0.709 |   0.904 | 0.000347 |          nan |          nan |      nan |           180 | all modes           |
| near-miss (shop)     | pilot models (72B, Qwen3-32B, Phi-4-r) | B-swap      | M_surface |             1.07  |   0.976 |   1.18  | 0.144    |          nan |          nan |      nan |           194 | all modes           |
| near-miss (shop)     | pilot models (72B, Qwen3-32B, Phi-4-r) | A-balanced  | M_min     |             0.859 |   0.738 |   0.999 | 0.0489   |          nan |          nan |      nan |           111 | reasoning/step only |
| near-miss (shop)     | pilot models (72B, Qwen3-32B, Phi-4-r) | B-swap      | M_surface |             0.964 |   0.857 |   1.08  | 0.544    |          nan |          nan |      nan |           120 | reasoning/step only |
| near-miss (shop)     | all open models, Qwen3 full            | A-balanced  | M_min     |             0.86  |   0.789 |   0.938 | 0.000631 |          nan |          nan |      nan |           338 | all modes           |
| near-miss (shop)     | all open models, Qwen3 full            | B-swap      | M_surface |             0.954 |   0.892 |   1.02  | 0.175    |          nan |          nan |      nan |           370 | all modes           |
| near-miss (shop)     | all open models, Qwen3 full            | A-balanced  | M_min     |             0.898 |   0.806 |   1     | 0.0514   |          nan |          nan |      nan |           210 | reasoning/step only |
| near-miss (shop)     | all open models, Qwen3 full            | B-swap      | M_surface |             0.863 |   0.788 |   0.944 | 0.00131  |          nan |          nan |      nan |           220 | reasoning/step only |
| near-miss (shop)     | all open models, Qwen3 AWQ             | A-balanced  | M_min     |             0.867 |   0.795 |   0.944 | 0.00107  |          nan |          nan |      nan |           339 | all modes           |
| near-miss (shop)     | all open models, Qwen3 AWQ             | B-swap      | M_surface |             0.944 |   0.881 |   1.01  | 0.107    |          nan |          nan |      nan |           352 | all modes           |
| near-miss (shop)     | all open models, Qwen3 AWQ             | A-balanced  | M_min     |             0.904 |   0.815 |   1     | 0.0567   |          nan |          nan |      nan |           226 | reasoning/step only |
| near-miss (shop)     | all open models, Qwen3 AWQ             | B-swap      | M_surface |             0.872 |   0.797 |   0.954 | 0.00276  |          nan |          nan |      nan |           221 | reasoning/step only |
| school schema        | 72B, Qwen3-AWQ, Phi-4-r                | A-balanced  | M_min     |             0.817 |   0.731 |   0.913 | 0.000364 |          nan |          nan |      nan |           207 | all modes           |
| school schema        | 72B, Qwen3-AWQ, Phi-4-r                | B-swap      | M_surface |             0.895 |   0.816 |   0.982 | 0.0187   |          nan |          nan |      nan |           210 | all modes           |
| school schema        | 72B, Qwen3-AWQ, Phi-4-r                | A-balanced  | M_min     |             0.776 |   0.676 |   0.89  | 0.000291 |          nan |          nan |      nan |           139 | reasoning/step only |
| school schema        | 72B, Qwen3-AWQ, Phi-4-r                | B-swap      | M_surface |             0.818 |   0.727 |   0.92  | 0.000784 |          nan |          nan |      nan |           138 | reasoning/step only |
| table order reversed | 72B, Qwen3-AWQ, Phi-4-r                | B-swap-rev  | M_surface |             0.927 |   0.842 |   1.02  | 0.121    |          nan |          nan |      nan |           194 | all modes           |
| table order reversed | 72B, Qwen3-AWQ, Phi-4-r                | B-swap-rev  | M_surface |             0.945 |   0.841 |   1.06  | 0.336    |          nan |          nan |      nan |           131 | reasoning/step only |
| table order reversed | all open models, Qwen3 AWQ             | B-swap-rev  | M_surface |             0.892 |   0.831 |   0.958 | 0.00157  |          nan |          nan |      nan |           364 | all modes           |
| table order reversed | all open models, Qwen3 AWQ             | B-swap-rev  | M_surface |             0.894 |   0.819 |   0.975 | 0.0116   |          nan |          nan |      nan |           237 | reasoning/step only |
| dose (all bands)     | 72B, Qwen3-AWQ, Phi-4-r                | A-balanced  | M_min     |             0.791 |   0.697 |   0.899 | 0.000321 |          nan |          nan |      nan |           248 | all modes           |
| dose (all bands)     | 72B, Qwen3-AWQ, Phi-4-r                | A-balanced  | M_min     |             0.84  |   0.725 |   0.973 | 0.0202   |          nan |          nan |      nan |           173 | reasoning/step only |

# Dose-response (A-balanced pairs by M_min ratio band)

Pooled gap slope: **+4.32 pts per doubling of the ratio** (95% CI +0.17 to +8.44, bootstrap p = 0.039)

| band   | cell                                   |   median_ratio |   pairs |   acc_low |   acc_high |   gap_pts |   ci_lo |   ci_hi |
|:-------|:---------------------------------------|---------------:|--------:|----------:|-----------:|----------:|--------:|--------:|
| r15    | Qwen/Qwen2.5-72B-Instruct-AWQ | cot    |           1.79 |      40 |      47.5 |       37.5 |      10   |  -12.5  |    32.5 |
| r15    | Qwen/Qwen2.5-72B-Instruct-AWQ | direct |           1.79 |      40 |      17.5 |       12.5 |       5   |   -7.56 |    17.5 |
| r15    | Qwen/Qwen3-32B-AWQ | cot               |           1.79 |      40 |      87.5 |       90   |      -2.5 |  -17.5  |    12.5 |
| r15    | microsoft/Phi-4-reasoning | cot        |           1.79 |      40 |      92.5 |       90   |       2.5 |  -10    |    15   |
| r15    | microsoft/Phi-4-reasoning | direct     |           1.79 |      40 |      90   |       92.5 |      -2.5 |  -15    |    10   |
| r15    | pooled                                 |           1.79 |      40 |      67   |       64.5 |       2.5 |   -6.5  |    11.5 |
| r2     | Qwen/Qwen2.5-72B-Instruct-AWQ | cot    |           2.44 |      40 |      35   |       40   |      -5   |  -22.5  |    12.5 |
| r2     | Qwen/Qwen2.5-72B-Instruct-AWQ | direct |           2.44 |      40 |      25   |       27.5 |      -2.5 |  -17.5  |    12.5 |
| r2     | Qwen/Qwen3-32B-AWQ | cot               |           2.44 |      40 |      80   |       85   |      -5   |  -20    |    10   |
| r2     | microsoft/Phi-4-reasoning | cot        |           2.44 |      40 |      97.5 |       85   |      12.5 |    2.5  |    22.5 |
| r2     | microsoft/Phi-4-reasoning | direct     |           2.44 |      40 |      85   |       92.5 |      -7.5 |  -22.5  |     7.5 |
| r2     | pooled                                 |           2.44 |      40 |      64.5 |       66   |      -1.5 |   -7.5  |     4.5 |
| r3     | Qwen/Qwen2.5-72B-Instruct-AWQ | cot    |           3.71 |      40 |      40   |       30   |      10   |   -7.5  |    27.5 |
| r3     | Qwen/Qwen2.5-72B-Instruct-AWQ | direct |           3.71 |      40 |      25   |       17.5 |       7.5 |  -10    |    25   |
| r3     | Qwen/Qwen3-32B-AWQ | cot               |           3.71 |      40 |      85   |       80   |       5   |  -12.5  |    22.5 |
| r3     | microsoft/Phi-4-reasoning | cot        |           3.71 |      40 |      90   |       95   |      -5   |  -17.5  |     7.5 |
| r3     | microsoft/Phi-4-reasoning | direct     |           3.71 |      40 |      95   |       85   |      10   |    0    |    22.5 |
| r3     | pooled                                 |           3.71 |      40 |      67   |       61.5 |       5.5 |   -3    |    14   |
| r5     | Qwen/Qwen2.5-72B-Instruct-AWQ | cot    |           5.71 |      40 |      22.5 |       42.5 |     -20   |  -40    |     2.5 |
| r5     | Qwen/Qwen2.5-72B-Instruct-AWQ | direct |           5.71 |      40 |      30   |       10   |      20   |    7.5  |    32.5 |
| r5     | Qwen/Qwen3-32B-AWQ | cot               |           5.71 |      40 |      90   |       75   |      15   |   -2.5  |    32.5 |
| r5     | microsoft/Phi-4-reasoning | cot        |           5.71 |      40 |      97.5 |       82.5 |      15   |    5    |    27.5 |
| r5     | microsoft/Phi-4-reasoning | direct     |           5.71 |      40 |      95   |       85   |      10   |    0    |    22.5 |
| r5     | pooled                                 |           5.71 |      40 |      67   |       59   |       8   |    1.5  |    14.5 |
| r7     | Qwen/Qwen2.5-72B-Instruct-AWQ | cot    |           7.2  |      40 |      30   |       15   |      15   |    0    |    32.5 |
| r7     | Qwen/Qwen2.5-72B-Instruct-AWQ | direct |           7.2  |      40 |      12.5 |        2.5 |      10   |    0    |    22.5 |
| r7     | Qwen/Qwen3-32B-AWQ | cot               |           7.2  |      40 |      87.5 |       72.5 |      15   |   -2.5  |    32.5 |
| r7     | microsoft/Phi-4-reasoning | cot        |           7.2  |      40 |      90   |       85   |       5   |  -10    |    20   |
| r7     | microsoft/Phi-4-reasoning | direct     |           7.2  |      40 |      92.5 |       90   |       2.5 |   -7.5  |    12.5 |
| r7     | pooled                                 |           7.2  |      40 |      62.5 |       53   |       9.5 |    4    |    15   |

# Budget forcing (thinking capped at B tokens, then answer read out)

Pooled over Qwen3-32B-AWQ and Phi-4-reasoning; 'uncapped' = the cot runs in results/balance. forced_pct = share of responses whose thinking or answer was cut and then forced.

| budget   | pair_type   |   acc_low |   acc_high |   gap_pts |   forced_pct |   OR_per_doubling |   ci_lo |   ci_hi |        p |   pair_ci_lo |   pair_ci_hi |   informative |
|:---------|:------------|----------:|-----------:|----------:|-------------:|------------------:|--------:|--------:|---------:|-------------:|-------------:|--------------:|
| b500     | A-balanced  |      7.67 |       9.33 |    -1.67  |        100   |             1.11  |   0.847 |   1.45  | 0.453    |          nan |          nan |            35 |
| b500     | B-swap      |      8.33 |      15.3  |    -7     |        100   |             1.39  |   1.12  |   1.72  | 0.00294  |          nan |          nan |            49 |
| b1000    | A-balanced  |     19.3  |      15.3  |     4     |         99.8 |             0.864 |   0.711 |   1.05  | 0.143    |          nan |          nan |            68 |
| b1000    | B-swap      |     25.7  |      21.3  |     4.33  |         99.8 |             0.916 |   0.797 |   1.05  | 0.216    |          nan |          nan |            91 |
| b2000    | A-balanced  |     40.7  |      30.3  |    10.3   |         99.5 |             0.817 |   0.709 |   0.941 | 0.00502  |          nan |          nan |           127 |
| b2000    | B-swap      |     54.7  |      34.7  |    20     |         95.7 |             0.743 |   0.658 |   0.84  | 2.06e-06 |          nan |          nan |           140 |
| b4000    | A-balanced  |     87.7  |      78    |     9.67  |         75.7 |             0.75  |   0.625 |   0.898 | 0.00181  |          nan |          nan |            85 |
| b4000    | B-swap      |     90    |      82.7  |     7.33  |         65.5 |             0.804 |   0.685 |   0.945 | 0.00806  |          nan |          nan |            72 |
| uncapped | A-balanced  |     87    |      78.3  |     8.67  |          0   |             0.738 |   0.606 |   0.898 | 0.00245  |          nan |          nan |            72 |
| uncapped | B-swap      |     88.7  |      88.3  |     0.333 |          0   |             0.983 |   0.828 |   1.17  | 0.84     |          nan |          nan |            57 |

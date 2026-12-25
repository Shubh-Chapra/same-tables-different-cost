# Pooled within-pair effects

Conditional logit of correctness on log2(metric), grouped by (model, mode, pair); OR < 1 means larger intermediate state, lower accuracy. pair_ci/pair_p resample whole pairs.

| set                     | models                                 | pair_type   | metric         |   OR_per_doubling |   ci_lo |   ci_hi |        p |   pair_ci_lo |   pair_ci_hi |   pair_p |   informative | modes               |
|:------------------------|:---------------------------------------|:------------|:---------------|------------------:|--------:|--------:|---------:|-------------:|-------------:|---------:|--------------:|:--------------------|
| near-miss (shop)        | pilot models (72B, Qwen3-32B, Phi-4-r) | A-balanced  | M_min          |             0.801 |   0.709 |   0.904 | 0.000347 |        0.711 |        0.902 |    0.001 |           180 | all modes           |
| near-miss (shop)        | pilot models (72B, Qwen3-32B, Phi-4-r) | B-swap      | M_surface      |             1.07  |   0.976 |   1.18  | 0.144    |        0.976 |        1.19  |    0.16  |           194 | all modes           |
| near-miss (shop)        | pilot models (72B, Qwen3-32B, Phi-4-r) | A-balanced  | M_min          |             0.859 |   0.738 |   0.999 | 0.0489   |        0.738 |        0.993 |    0.044 |           111 | reasoning/step only |
| near-miss (shop)        | pilot models (72B, Qwen3-32B, Phi-4-r) | B-swap      | M_surface      |             0.964 |   0.857 |   1.08  | 0.544    |        0.851 |        1.1   |    0.54  |           120 | reasoning/step only |
| near-miss (shop)        | all open models, Qwen3 full            | A-balanced  | M_min          |             0.86  |   0.789 |   0.938 | 0.000631 |        0.782 |        0.944 |    0.004 |           338 | all modes           |
| near-miss (shop)        | all open models, Qwen3 full            | B-swap      | M_surface      |             0.954 |   0.892 |   1.02  | 0.175    |        0.887 |        1.03  |    0.218 |           370 | all modes           |
| near-miss (shop)        | all open models, Qwen3 full            | A-balanced  | M_min          |             0.898 |   0.806 |   1     | 0.0514   |        0.806 |        1     |    0.068 |           210 | reasoning/step only |
| near-miss (shop)        | all open models, Qwen3 full            | B-swap      | M_surface      |             0.863 |   0.788 |   0.944 | 0.00131  |        0.777 |        0.958 |    0.004 |           220 | reasoning/step only |
| near-miss (shop)        | all open models, Qwen3 AWQ             | A-balanced  | M_min          |             0.867 |   0.795 |   0.944 | 0.00107  |        0.788 |        0.947 |    0.001 |           339 | all modes           |
| near-miss (shop)        | all open models, Qwen3 AWQ             | B-swap      | M_surface      |             0.944 |   0.881 |   1.01  | 0.107    |        0.882 |        1.02  |    0.128 |           352 | all modes           |
| near-miss (shop)        | all open models, Qwen3 AWQ             | A-balanced  | M_min          |             0.904 |   0.815 |   1     | 0.0567   |        0.808 |        0.997 |    0.046 |           226 | reasoning/step only |
| near-miss (shop)        | all open models, Qwen3 AWQ             | B-swap      | M_surface      |             0.872 |   0.797 |   0.954 | 0.00276  |        0.786 |        0.956 |    0.004 |           221 | reasoning/step only |
| school schema           | 72B, Qwen3-AWQ, Phi-4-r                | A-balanced  | M_min          |             0.817 |   0.731 |   0.913 | 0.000364 |        0.723 |        0.917 |    0.001 |           207 | all modes           |
| school schema           | 72B, Qwen3-AWQ, Phi-4-r                | B-swap      | M_surface      |             0.895 |   0.816 |   0.982 | 0.0187   |        0.817 |        0.974 |    0.012 |           210 | all modes           |
| school schema           | 72B, Qwen3-AWQ, Phi-4-r                | A-balanced  | M_min          |             0.776 |   0.676 |   0.89  | 0.000291 |        0.669 |        0.89  |    0.002 |           139 | reasoning/step only |
| school schema           | 72B, Qwen3-AWQ, Phi-4-r                | B-swap      | M_surface      |             0.818 |   0.727 |   0.92  | 0.000784 |        0.729 |        0.906 |    0.001 |           138 | reasoning/step only |
| table order reversed    | 72B, Qwen3-AWQ, Phi-4-r                | B-swap-rev  | M_surface      |             0.927 |   0.842 |   1.02  | 0.121    |        0.837 |        1.02  |    0.114 |           194 | all modes           |
| table order reversed    | 72B, Qwen3-AWQ, Phi-4-r                | B-swap-rev  | M_surface      |             0.945 |   0.841 |   1.06  | 0.336    |        0.838 |        1.06  |    0.322 |           131 | reasoning/step only |
| table order reversed    | all open models, Qwen3 AWQ             | B-swap-rev  | M_surface      |             0.892 |   0.831 |   0.958 | 0.00157  |        0.824 |        0.953 |    0.001 |           364 | all modes           |
| table order reversed    | all open models, Qwen3 AWQ             | B-swap-rev  | M_surface      |             0.894 |   0.819 |   0.975 | 0.0116   |        0.823 |        0.968 |    0.002 |           237 | reasoning/step only |
| dose (all bands)        | 72B, Qwen3-AWQ, Phi-4-r                | A-balanced  | M_min          |             0.791 |   0.697 |   0.899 | 0.000321 |        0.692 |        0.894 |    0.001 |           248 | all modes           |
| dose (all bands)        | 72B, Qwen3-AWQ, Phi-4-r                | A-balanced  | M_min          |             0.84  |   0.725 |   0.973 | 0.0202   |        0.732 |        0.968 |    0.01  |           173 | reasoning/step only |
| near-miss, new families | Llama, Gemma                  | A-balanced  | M_min          |             0.869 |   0.767 |   0.985 | 0.028    |        0.769 |        0.975 |    0.016 |           160 | all modes           |
| near-miss, new families | Llama, Gemma                  | B-swap      | M_surface      |             0.828 |   0.747 |   0.919 | 0.000378 |        0.746 |        0.914 |    0.001 |           177 | all modes           |
| near-miss, new families | Llama, Gemma                  | A-balanced  | M_min          |             0.883 |   0.767 |   1.02  | 0.0868   |        0.769 |        1.01  |    0.076 |           123 | reasoning/step only |
| near-miss, new families | Llama, Gemma                  | B-swap      | M_surface      |             0.676 |   0.589 |   0.775 | 1.99e-08 |        0.591 |        0.765 |    0.001 |           130 | reasoning/step only |
| near-miss, new families | all seven open models, Qwen3 AWQ       | A-balanced  | M_min          |             0.867 |   0.808 |   0.931 | 8.16e-05 |        0.809 |        0.933 |    0.001 |           499 | all modes           |
| near-miss, new families | all seven open models, Qwen3 AWQ       | B-swap      | M_surface      |             0.906 |   0.855 |   0.959 | 0.000742 |        0.856 |        0.957 |    0.002 |           529 | all modes           |
| near-miss, new families | all seven open models, Qwen3 AWQ       | A-balanced  | M_min          |             0.897 |   0.825 |   0.975 | 0.0108   |        0.826 |        0.977 |    0.016 |           349 | reasoning/step only |
| near-miss, new families | all seven open models, Qwen3 AWQ       | B-swap      | M_surface      |             0.801 |   0.744 |   0.862 | 4.01e-09 |        0.74  |        0.86  |    0.001 |           351 | reasoning/step only |
| SUM queries             | 72B, Qwen3-AWQ, Phi-4-r                | A-balanced  | M_min          |             0.748 |   0.655 |   0.853 | 1.65e-05 |        0.65  |        0.842 |    0.001 |           159 | all modes           |
| SUM queries             | 72B, Qwen3-AWQ, Phi-4-r                | joint       | log2_M_min     |             0.777 |   0.672 |   0.898 | 0.000652 |      nan     |      nan     |  nan     |           159 | all modes           |
| SUM queries             | 72B, Qwen3-AWQ, Phi-4-r                | joint       | log2_M_surface |             0.89  |   0.736 |   1.08  | 0.229    |      nan     |      nan     |  nan     |           159 | all modes           |
| SUM queries             | 72B, Qwen3-AWQ, Phi-4-r                | A-balanced  | M_min          |             0.716 |   0.613 |   0.836 | 2.52e-05 |        0.607 |        0.828 |    0.001 |           121 | reasoning/step only |
| SUM queries             | 72B, Qwen3-AWQ, Phi-4-r                | joint       | log2_M_min     |             0.756 |   0.633 |   0.902 | 0.0019   |      nan     |      nan     |  nan     |           121 | reasoning/step only |
| SUM queries             | 72B, Qwen3-AWQ, Phi-4-r                | joint       | log2_M_surface |             0.874 |   0.7   |   1.09  | 0.234    |      nan     |      nan     |  nan     |           121 | reasoning/step only |
| 4-table star            | 72B, Qwen3-AWQ, Phi-4-r                | A-balanced  | M_min          |             0.815 |   0.723 |   0.918 | 0.000782 |        0.721 |        0.915 |    0.001 |           193 | all modes           |
| 4-table star            | 72B, Qwen3-AWQ, Phi-4-r                | joint       | log2_M_min     |             0.812 |   0.718 |   0.919 | 0.000959 |      nan     |      nan     |  nan     |           193 | all modes           |
| 4-table star            | 72B, Qwen3-AWQ, Phi-4-r                | joint       | log2_M_surface |             1.02  |   0.856 |   1.21  | 0.845    |      nan     |      nan     |  nan     |           193 | all modes           |
| 4-table star            | 72B, Qwen3-AWQ, Phi-4-r                | A-balanced  | M_min          |             0.729 |   0.626 |   0.849 | 4.7e-05  |        0.613 |        0.845 |    0.001 |           129 | reasoning/step only |
| 4-table star            | 72B, Qwen3-AWQ, Phi-4-r                | joint       | log2_M_min     |             0.738 |   0.631 |   0.864 | 0.00015  |      nan     |      nan     |  nan     |           129 | reasoning/step only |
| 4-table star            | 72B, Qwen3-AWQ, Phi-4-r                | joint       | log2_M_surface |             0.937 |   0.753 |   1.17  | 0.563    |      nan     |      nan     |  nan     |           129 | reasoning/step only |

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

| budget_set   | budget   | pair_type   |   acc_low |   acc_high |   gap_pts |   forced_pct |   OR_per_doubling |   ci_lo |   ci_hi |        p |   pair_ci_lo |   pair_ci_hi |   informative |
|:-------------|:---------|:------------|----------:|-----------:|----------:|-------------:|------------------:|--------:|--------:|---------:|-------------:|-------------:|--------------:|
| shop         | b500     | A-balanced  |      7.67 |       9.33 |    -1.67  |        100   |             1.11  |   0.847 |   1.45  | 0.453    |        0.841 |        1.47  |            35 |
| shop         | b500     | B-swap      |      8.33 |      15.3  |    -7     |        100   |             1.39  |   1.12  |   1.72  | 0.00294  |        1.12  |        1.83  |            49 |
| shop         | b1000    | A-balanced  |     19.3  |      15.3  |     4     |         99.8 |             0.864 |   0.711 |   1.05  | 0.143    |        0.698 |        1.04  |            68 |
| shop         | b1000    | B-swap      |     25.7  |      21.3  |     4.33  |         99.8 |             0.916 |   0.797 |   1.05  | 0.216    |        0.785 |        1.07  |            91 |
| shop         | b2000    | A-balanced  |     40.7  |      30.3  |    10.3   |         99.5 |             0.817 |   0.709 |   0.941 | 0.00502  |        0.705 |        0.947 |           127 |
| shop         | b2000    | B-swap      |     54.7  |      34.7  |    20     |         95.7 |             0.743 |   0.658 |   0.84  | 2.06e-06 |        0.646 |        0.841 |           140 |
| shop         | b3000    | A-balanced  |     70    |      62    |     8     |         92.2 |             0.869 |   0.76  |   0.994 | 0.0402   |        0.764 |        0.989 |           140 |
| shop         | b3000    | B-swap      |     79    |      67    |    12     |         84   |             0.814 |   0.72  |   0.92  | 0.000966 |        0.705 |        0.918 |           126 |
| shop         | b4000    | A-balanced  |     87.7  |      78    |     9.67  |         75.7 |             0.75  |   0.625 |   0.898 | 0.00181  |        0.634 |        0.88  |            85 |
| shop         | b4000    | B-swap      |     90    |      82.7  |     7.33  |         65.5 |             0.804 |   0.685 |   0.945 | 0.00806  |        0.686 |        0.929 |            72 |
| shop         | uncapped | A-balanced  |     87    |      78.3  |     8.67  |          0   |             0.738 |   0.606 |   0.898 | 0.00245  |        0.599 |        0.901 |            72 |
| shop         | uncapped | B-swap      |     88.7  |      88.3  |     0.333 |          0   |             0.983 |   0.828 |   1.17  | 0.84     |        0.816 |        1.18  |            57 |
| school       | b2000    | A-balanced  |     50.7  |      38.7  |    12     |         96.7 |             0.812 |   0.708 |   0.933 | 0.00323  |        0.696 |        0.947 |           134 |
| school       | b2000    | B-swap      |     56.7  |      42.3  |    14.3   |         94.2 |             0.81  |   0.72  |   0.912 | 0.00046  |        0.715 |        0.906 |           141 |
| school       | b3000    | A-balanced  |     78.3  |      65.3  |    13     |         86   |             0.733 |   0.623 |   0.861 | 0.000161 |        0.611 |        0.857 |           107 |
| school       | b3000    | B-swap      |     78    |      65.7  |    12.3   |         78.2 |             0.786 |   0.687 |   0.899 | 0.000431 |        0.68  |        0.897 |           109 |
| school       | b4000    | A-balanced  |     82.7  |      71.7  |    11     |         61.5 |             0.782 |   0.669 |   0.914 | 0.00194  |        0.67  |        0.891 |           109 |
| school       | b4000    | B-swap      |     85.3  |      77    |     8.33  |         50.3 |             0.827 |   0.715 |   0.956 | 0.01     |        0.704 |        0.963 |            93 |
| school       | uncapped | A-balanced  |     90    |      77.3  |    12.7   |          0   |             0.659 |   0.541 |   0.803 | 3.42e-05 |        0.525 |        0.787 |            80 |
| school       | uncapped | B-swap      |     89    |      78.7  |    10.3   |          0   |             0.741 |   0.626 |   0.876 | 0.000471 |        0.63  |        0.858 |            75 |

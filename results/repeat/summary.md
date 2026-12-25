# Repeated sampling (A-balanced pairs, 5 samples per prompt)

gap: low minus high twin in points, mean over samples, 95% CI over pairs. OR: conditional logit on log2 M_min within pair x cell x sample, CI from resampling whole pairs. single_sample_gap: the original one-sample step-by-step run of the same model.

| scope                                |   acc_low |   acc_high |   gap |   gap_ci_lo |   gap_ci_hi |   pairs |   OR_per_doubling |   or_ci_lo |   or_ci_hi |   p_boot |   informative |   single_sample_gap |   share_instances_unanimous |
|:-------------------------------------|----------:|-----------:|------:|------------:|------------:|--------:|------------------:|-----------:|-----------:|---------:|--------------:|--------------------:|----------------------------:|
| all cells                            |      67.3 |       61.1 |  6.2  |       3.4   |        8.73 |     150 |             0.862 |      0.81  |      0.918 |  0.001   |          1020 |              nan    |                       nan   |
| Phi-4-reasoning | cot                |      92.1 |       89.2 |  2.93 |      -0.4   |        6.27 |     150 |             0.863 |      0.729 |      1.02  |  0.107   |           126 |                6.67 |                        66.7 |
| Qwen2.5-72B-Instruct-AWQ | cot_t07   |      29.5 |       23.6 |  5.87 |       0.397 |       11.3  |     150 |             0.886 |      0.782 |      0.994 |  0.04    |           286 |               -3.33 |                        34   |
| Qwen3-32B-AWQ | cot                  |      83.2 |       72.4 | 10.8  |       6     |       15.5  |     150 |             0.769 |      0.698 |      0.863 |  0.00333 |           253 |               10.7  |                        40.3 |
| llama-3.3-70b-instruct-awq | cot_t07 |      64.5 |       59.3 |  5.2  |      -0.937 |       11.2  |     150 |             0.913 |      0.826 |      1.02  |  0.08    |           355 |                8.67 |                        28.3 |

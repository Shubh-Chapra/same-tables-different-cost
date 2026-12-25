# Output tokens on high- vs low-state twins

ratio = geometric mean of (high+1)/(low+1) output tokens; 95% bootstrap CI over pairs. Cells where either twin's median output is < 40 tokens are answer-only and skipped.

| model                         | mode   | family     |   pairs |   median_low |   median_high |   ratio |   ci_lo |   ci_hi |   share_high_longer |
|:------------------------------|:-------|:-----------|--------:|-------------:|--------------:|--------:|--------:|--------:|--------------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced |     200 |   596        |    844        |   1.16  |   1.06  |    1.26 |               0.635 |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced |     200 |     4.5e+03  |      4.59e+03 |   0.996 |   0.92  |    1.08 |               0.49  |
| microsoft/Phi-4-reasoning     | cot    | A-balanced |     200 |     4.55e+03 |      4.88e+03 |   1.04  |   0.982 |    1.1  |               0.53  |
| microsoft/Phi-4-reasoning     | direct | A-balanced |     200 |     3.44e+03 |      3.82e+03 |   1.1   |   1.04  |    1.16 |               0.61  |

## Identifiers written in visible Claude direct-mode answers (medians)

_none_

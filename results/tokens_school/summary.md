# Output tokens on high- vs low-state twins

ratio = geometric mean of (high+1)/(low+1) output tokens; 95% bootstrap CI over pairs. Cells where either twin's median output is < 40 tokens are answer-only and skipped.

| model                         | mode   | family     |   pairs |   median_low |   median_high |   ratio |   ci_lo |   ci_hi |   share_high_longer |
|:------------------------------|:-------|:-----------|--------:|-------------:|--------------:|--------:|--------:|--------:|--------------------:|
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | A-balanced |     150 |   566        |    991        |    1.33 |    1.16 |    1.51 |               0.68  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot    | B-swap     |     150 |   558        |    660        |    1.48 |    1.31 |    1.67 |               0.627 |
| Qwen/Qwen3-32B-AWQ            | cot    | A-balanced |     150 |     4.84e+03 |      5.24e+03 |    1.11 |    1.03 |    1.19 |               0.58  |
| Qwen/Qwen3-32B-AWQ            | cot    | B-swap     |     150 |     4.12e+03 |      4.62e+03 |    1.15 |    1.05 |    1.26 |               0.607 |
| microsoft/Phi-4-reasoning     | cot    | A-balanced |     150 |     4.09e+03 |      4.18e+03 |    1.08 |    1.01 |    1.16 |               0.567 |
| microsoft/Phi-4-reasoning     | cot    | B-swap     |     150 |     3.49e+03 |      4.27e+03 |    1.4  |    1.29 |    1.53 |               0.773 |
| microsoft/Phi-4-reasoning     | direct | A-balanced |     150 |     2.89e+03 |      3.17e+03 |    1.17 |    1.07 |    1.27 |               0.627 |
| microsoft/Phi-4-reasoning     | direct | B-swap     |     150 |     2.18e+03 |      3.3e+03  |    1.53 |    1.4  |    1.69 |               0.773 |

## Identifiers written in visible Claude direct-mode answers (medians)

_none_

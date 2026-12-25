# Output tokens on high- vs low-state twins

ratio = geometric mean of (high+1)/(low+1) output tokens; 95% bootstrap CI over pairs. Cells where either twin's median output is < 40 tokens are answer-only and skipped.

| model                         | mode    | family     |   pairs |   median_low |   median_high |   ratio |   ci_lo |   ci_hi |   share_high_longer |
|:------------------------------|:--------|:-----------|--------:|-------------:|--------------:|--------:|--------:|--------:|--------------------:|
| Qwen/Qwen2.5-14B-Instruct     | cot     | A-balanced |     150 |   452        |    763        |   1.41  |   1.2   |    1.68 |               0.667 |
| Qwen/Qwen2.5-14B-Instruct     | cot     | B-swap     |     150 |   422        |    507        |   1.42  |   1.21  |    1.67 |               0.64  |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot     | A-balanced |     150 |   560        |    974        |   1.33  |   1.19  |    1.48 |               0.733 |
| Qwen/Qwen2.5-72B-Instruct-AWQ | cot     | B-swap     |     150 |   548        |    820        |   1.54  |   1.37  |    1.75 |               0.66  |
| Qwen/Qwen3-32B                | cot     | A-balanced |     150 |     5.11e+03 |      5.94e+03 |   1.16  |   1.08  |    1.25 |               0.64  |
| Qwen/Qwen3-32B                | cot     | B-swap     |     150 |     4.3e+03  |      4.87e+03 |   1.18  |   1.1   |    1.27 |               0.64  |
| Qwen/Qwen3-32B-AWQ            | cot     | A-balanced |     150 |     5.01e+03 |      5.16e+03 |   1.11  |   1.02  |    1.19 |               0.547 |
| Qwen/Qwen3-32B-AWQ            | cot     | B-swap     |     150 |     4.2e+03  |      4.62e+03 |   1.14  |   1.04  |    1.25 |               0.613 |
| claude-haiku-5-5              | cot     | A-balanced |     150 |   810        |      1.06e+03 |   1.2   |   1.12  |    1.3  |               0.62  |
| claude-haiku-5-5              | cot     | B-swap     |     150 |   546        |      1.08e+03 |   1.83  |   1.73  |    1.94 |               0.973 |
| claude-haiku-5-5              | cot_low | A-balanced |     150 |   556        |    773        |   1.18  |   1.1   |    1.27 |               0.653 |
| claude-haiku-5-5              | cot_low | B-swap     |     150 |   477        |    789        |   1.67  |   1.6   |    1.76 |               0.96  |
| claude-sonnet-5-5             | cot     | A-balanced |     150 |   186        |    358        |   1.75  |   1.63  |    1.88 |               0.88  |
| claude-sonnet-5-5             | cot     | B-swap     |     150 |   182        |    216        |   1.24  |   1.18  |    1.31 |               0.773 |
| claude-sonnet-5-5             | direct  | A-balanced |     150 |   124        |    167        |   1.46  |   1.38  |    1.55 |               0.82  |
| claude-sonnet-5-5             | direct  | B-swap     |     150 |   129        |    126        |   1.02  |   0.974 |    1.06 |               0.52  |
| microsoft/Phi-4-reasoning     | cot     | A-balanced |     150 |     4.64e+03 |      4.83e+03 |   1.08  |   1.02  |    1.14 |               0.553 |
| microsoft/Phi-4-reasoning     | cot     | B-swap     |     150 |     4.05e+03 |      4.65e+03 |   1.18  |   1.12  |    1.26 |               0.68  |
| microsoft/Phi-4-reasoning     | direct  | A-balanced |     150 |     3.54e+03 |      3.88e+03 |   1.13  |   1.05  |    1.21 |               0.627 |
| microsoft/Phi-4-reasoning     | direct  | B-swap     |     150 |     3.08e+03 |      3.76e+03 |   1.34  |   1.23  |    1.45 |               0.727 |
| microsoft/phi-4               | cot     | A-balanced |     150 |   604        |    767        |   1.21  |   1.08  |    1.36 |               0.64  |
| microsoft/phi-4               | cot     | B-swap     |     150 |   562        |    546        |   0.994 |   0.908 |    1.09 |               0.453 |

## Identifiers written in visible Claude direct-mode answers (medians)

| model             | family     | small_side   |   pairs |   prod_ids_low |   order_ids_low |   prod_ids_high |   order_ids_high |
|:------------------|:-----------|:-------------|--------:|---------------:|----------------:|----------------:|-----------------:|
| claude-sonnet-5-5 | A-balanced | customers    |      72 |              8 |               5 |            19   |              4   |
| claude-sonnet-5-5 | A-balanced | products     |      78 |              9 |               3 |            20.5 |              4.5 |
| claude-sonnet-5-5 | B-swap     | customers    |     150 |             10 |               5 |            10   |              3   |

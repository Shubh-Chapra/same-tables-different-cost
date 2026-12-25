# BIRD real-data check

174 questions, 348 context databases, 3463 responses. Logistic regression with controls `l_tokens + l_rows + C(k) + l_answer` and a model-mode fixed effect; SE clustered by question. OR < 1: larger intermediate state, lower accuracy, beyond input size. 'within question' rows: conditional logit comparing the two context databases of the same question within each model-mode cell (controls log tokens, log answer; n = informative question-cell groups; CI and p from resampling whole questions).

## Accuracy by cell

| cell                              |       n |   acc |   unparsed |
|:----------------------------------|--------:|------:|-----------:|
| Phi-4-reasoning | cot             | 348.000 | 0.684 |      0.006 |
| Phi-4-reasoning | direct          | 348.000 | 0.652 |      0.080 |
| Qwen2.5-14B-Instruct | cot        | 348.000 | 0.302 |      0.017 |
| Qwen2.5-14B-Instruct | direct     | 348.000 | 0.184 |      0.000 |
| Qwen2.5-72B-Instruct-AWQ | cot    | 348.000 | 0.417 |      0.037 |
| Qwen2.5-72B-Instruct-AWQ | direct | 348.000 | 0.147 |      0.000 |
| Qwen3-32B-AWQ | cot               | 331.000 | 0.671 |      0.009 |
| Qwen3-32B-AWQ | direct            | 348.000 | 0.149 |      0.000 |
| phi-4 | cot                       | 348.000 | 0.448 |      0.006 |
| phi-4 | direct                    | 348.000 | 0.193 |      0.000 |

## Regressions

| scope                             | term       |   OR_per_doubling |   ci_lo |   ci_hi |        p |    n |   OR_tokens |   p_tokens |
|:----------------------------------|:-----------|------------------:|--------:|--------:|---------:|-----:|------------:|-----------:|
| all cells                         | l_mmin     |             0.554 |   0.483 |   0.635 | 2.03e-17 | 3463 |       0.56  |   0.000415 |
| all cells                         | l_msurf    |             0.772 |   0.67  |   0.89  | 0.000346 | 3463 |       0.444 |   1.57e-05 |
| all cells, joint                  | l_mmin     |             0.563 |   0.492 |   0.644 | 5.81e-17 | 3463 |       0.544 |   0.000387 |
| all cells, joint                  | l_msurf    |             0.968 |   0.847 |   1.11  | 0.64     | 3463 |       0.544 |   0.000387 |
| Phi-4-reasoning | cot             | l_mmin     |             0.67  |   0.528 |   0.85  | 0.000995 |  348 |       0.502 |   0.0176   |
| Phi-4-reasoning | cot             | l_msurf    |             1.02  |   0.83  |   1.26  | 0.825    |  348 |       0.517 |   0.0187   |
| Phi-4-reasoning | direct          | l_mmin     |             0.569 |   0.433 |   0.748 | 5.22e-05 |  348 |       0.349 |   0.00015  |
| Phi-4-reasoning | direct          | l_msurf    |             0.988 |   0.793 |   1.23  | 0.918    |  348 |       0.372 |   0.000218 |
| Qwen2.5-14B-Instruct | cot        | l_mmin     |             0.525 |   0.404 |   0.681 | 1.3e-06  |  348 |       0.486 |   0.0272   |
| Qwen2.5-14B-Instruct | cot        | l_msurf    |             0.63  |   0.497 |   0.799 | 0.000134 |  348 |       0.286 |   0.000515 |
| Qwen2.5-14B-Instruct | direct     | l_mmin     |             0.459 |   0.332 |   0.634 | 2.28e-06 |  348 |       0.758 |   0.388    |
| Qwen2.5-14B-Instruct | direct     | l_msurf    |             0.725 |   0.576 |   0.912 | 0.00602  |  348 |       0.503 |   0.0789   |
| Qwen2.5-72B-Instruct-AWQ | cot    | l_mmin     |             0.425 |   0.322 |   0.562 | 1.78e-09 |  348 |       0.544 |   0.0436   |
| Qwen2.5-72B-Instruct-AWQ | cot    | l_msurf    |             0.629 |   0.497 |   0.796 | 0.000116 |  348 |       0.348 |   0.00228  |
| Qwen2.5-72B-Instruct-AWQ | direct | l_mmin     |             0.394 |   0.251 |   0.618 | 4.97e-05 |  348 |       1.1   |   0.773    |
| Qwen2.5-72B-Instruct-AWQ | direct | l_msurf    |             0.673 |   0.538 |   0.841 | 0.000511 |  348 |       0.718 |   0.394    |
| Qwen3-32B-AWQ | cot               | l_mmin     |             0.695 |   0.509 |   0.95  | 0.0226   |  331 |       0.415 |   0.0102   |
| Qwen3-32B-AWQ | cot               | l_msurf    |             1.07  |   0.833 |   1.39  | 0.581    |  331 |       0.468 |   0.0182   |
| Qwen3-32B-AWQ | direct            | l_mmin     |             0.578 |   0.425 |   0.785 | 0.000455 |  348 |       1.08  |   0.836    |
| Qwen3-32B-AWQ | direct            | l_msurf    |             0.648 |   0.498 |   0.842 | 0.00119  |  348 |       0.721 |   0.462    |
| phi-4 | cot                       | l_mmin     |             0.524 |   0.416 |   0.659 | 3.3e-08  |  348 |       0.561 |   0.0644   |
| phi-4 | cot                       | l_msurf    |             0.757 |   0.625 |   0.917 | 0.00443  |  348 |       0.437 |   0.00926  |
| phi-4 | direct                    | l_mmin     |             0.654 |   0.485 |   0.88  | 0.00505  |  348 |       0.63  |   0.21     |
| phi-4 | direct                    | l_msurf    |             0.717 |   0.565 |   0.909 | 0.006    |  348 |       0.43  |   0.0582   |
| all cells, + near-miss            | l_mmin     |             0.555 |   0.482 |   0.638 | 1.69e-16 | 3463 |       0.564 |   0.000748 |
| all cells, + near-miss            | l_nearmiss |             1.01  |   0.901 |   1.14  | 0.836    | 3463 |       0.564 |   0.000748 |
| within question                   | l_mmin     |             0.709 |   0.487 |   0.937 | 0.012    |  425 |       0.924 | nan        |
| within question                   | l_msurf    |             0.838 |   0.63  |   1.13  | 0.238    |  425 |       0.906 | nan        |
| within question                   | l_mmin     |             0.667 |   0.465 |   0.944 | 0.026    |  425 |       0.893 | nan        |
| within question                   | l_msurf    |             1.09  |   0.792 |   1.52  | 0.656    |  425 |       0.893 | nan        |
| within question, + near-miss      | l_mmin     |             0.693 |   0.473 |   0.903 | 0.004    |  425 |       1.26  | nan        |
| within question, + near-miss      | l_nearmiss |             0.783 |   0.605 |   1.01  | 0.062    |  425 |       1.26  | nan        |

# Plan steering

600 instances x 2 instructions, 7200 responses, cells: Phi-4-reasoning | cot, Qwen2.5-72B-Instruct-AWQ | cot, Qwen3-32B-AWQ | cot, gemma-3-27b-it-quantized.w4a16 | cot, llama-3.3-70b-instruct-awq | cot, phi-4 | cot.

## Within-instance effect of the instructed plan's size (primary)

Conditional logit of correctness on log2 M_steered, grouped by instance x cell; CI/p_boot from resampling whole pairs (all cells only). 'followed' is post-treatment: secondary.

| scope                                | subset                            |   OR_per_doubling |   ci_lo |   ci_hi |   p_boot |   p_wald |   informative |
|:-------------------------------------|:----------------------------------|------------------:|--------:|--------:|---------:|---------:|--------------:|
| all cells                            | all responses                     |             0.858 |    0.82 |   0.896 |    0.001 | 1.23e-13 |          1361 |
| all cells                            | followed the plan (both versions) |             0.858 |    0.82 |   0.896 |    0.001 | 1.5e-13  |          1352 |
| Phi-4-reasoning | cot                | all responses                     |             1.01  |  nan    | nan     |  nan     | 0.823    |           133 |
| Phi-4-reasoning | cot                | followed the plan (both versions) |             1.03  |  nan    | nan     |  nan     | 0.675    |           124 |
| Qwen2.5-72B-Instruct-AWQ | cot       | all responses                     |             0.893 |  nan    | nan     |  nan     | 0.0183   |           242 |
| Qwen2.5-72B-Instruct-AWQ | cot       | followed the plan (both versions) |             0.893 |  nan    | nan     |  nan     | 0.0183   |           242 |
| Qwen3-32B-AWQ | cot                  | all responses                     |             0.934 |  nan    | nan     |  nan     | 0.195    |           222 |
| Qwen3-32B-AWQ | cot                  | followed the plan (both versions) |             0.934 |  nan    | nan     |  nan     | 0.195    |           222 |
| gemma-3-27b-it-quantized.w4a16 | cot | all responses                     |             0.728 |  nan    | nan     |  nan     | 4.7e-10  |           259 |
| gemma-3-27b-it-quantized.w4a16 | cot | followed the plan (both versions) |             0.728 |  nan    | nan     |  nan     | 4.7e-10  |           259 |
| llama-3.3-70b-instruct-awq | cot     | all responses                     |             0.874 |  nan    | nan     |  nan     | 0.00485  |           247 |
| llama-3.3-70b-instruct-awq | cot     | followed the plan (both versions) |             0.874 |  nan    | nan     |  nan     | 0.00485  |           247 |
| phi-4 | cot                          | all responses                     |             0.815 |  nan    | nan     |  nan     | 1.9e-05  |           258 |
| phi-4 | cot                          | followed the plan (both versions) |             0.815 |  nan    | nan     |  nan     | 1.9e-05  |           258 |

## Accuracy (%) by family, instruction and twin

'to low twin's small side': the low twin's instructed plan is the small one (gap predicted > 0). 'to its large side': the low twin gets the larger instructed plan (gap predicted < 0).

**all cells**

|                                            |   high |   low |   gap_low_minus_high | M_steered low / high   |
|:-------------------------------------------|-------:|------:|---------------------:|:-----------------------|
| ('A-balanced', 'to its large side')        |   47.1 |  52.6 |                  5.4 | 68 / 36                |
| ('A-balanced', "to low twin's small side") |   49.9 |  60.8 |                 10.9 | 6 / 37                 |
| ('B-swap', 'to its large side')            |   54.8 |  52.3 |                 -2.4 | 63 / 8                 |
| ('B-swap', "to low twin's small side")     |   57   |  72.1 |                 15.1 | 8 / 63                 |

**Phi-4-reasoning | cot**

|                                            |   high |   low |   gap_low_minus_high | M_steered low / high   |
|:-------------------------------------------|-------:|------:|---------------------:|:-----------------------|
| ('A-balanced', 'to its large side')        |   77.3 |  90.7 |                 13.3 | 68 / 36                |
| ('A-balanced', "to low twin's small side") |   82   |  83.3 |                  1.3 | 6 / 37                 |
| ('B-swap', 'to its large side')            |   88   |  87.3 |                 -0.7 | 63 / 8                 |
| ('B-swap', "to low twin's small side")     |   88   |  93.3 |                  5.3 | 8 / 63                 |

**Qwen2.5-72B-Instruct-AWQ | cot**

|                                            |   high |   low |   gap_low_minus_high | M_steered low / high   |
|:-------------------------------------------|-------:|------:|---------------------:|:-----------------------|
| ('A-balanced', 'to its large side')        |   28   |  24.7 |                 -3.3 | 68 / 36                |
| ('A-balanced', "to low twin's small side") |   34   |  28   |                 -6   | 6 / 37                 |
| ('B-swap', 'to its large side')            |   29.3 |  25.3 |                 -4   | 63 / 8                 |
| ('B-swap', "to low twin's small side")     |   30.7 |  45.3 |                 14.7 | 8 / 63                 |

**Qwen3-32B-AWQ | cot**

|                                            |   high |   low |   gap_low_minus_high | M_steered low / high   |
|:-------------------------------------------|-------:|------:|---------------------:|:-----------------------|
| ('A-balanced', 'to its large side')        |   56   |  76   |                 20   | 68 / 36                |
| ('A-balanced', "to low twin's small side") |   61.3 |  83.3 |                 22   | 6 / 37                 |
| ('B-swap', 'to its large side')            |   68.7 |  76.7 |                  8   | 63 / 8                 |
| ('B-swap', "to low twin's small side")     |   75.3 |  86.7 |                 11.3 | 8 / 63                 |

**gemma-3-27b-it-quantized.w4a16 | cot**

|                                            |   high |   low |   gap_low_minus_high | M_steered low / high   |
|:-------------------------------------------|-------:|------:|---------------------:|:-----------------------|
| ('A-balanced', 'to its large side')        |   33.3 |  26   |                 -7.3 | 68 / 36                |
| ('A-balanced', "to low twin's small side") |   30   |  54.7 |                 24.7 | 6 / 37                 |
| ('B-swap', 'to its large side')            |   43.3 |  28.7 |                -14.7 | 63 / 8                 |
| ('B-swap', "to low twin's small side")     |   46   |  62.7 |                 16.7 | 8 / 63                 |

**llama-3.3-70b-instruct-awq | cot**

|                                            |   high |   low |   gap_low_minus_high | M_steered low / high   |
|:-------------------------------------------|-------:|------:|---------------------:|:-----------------------|
| ('A-balanced', 'to its large side')        |   58   |  64   |                  6   | 68 / 36                |
| ('A-balanced', "to low twin's small side") |   58   |  74.7 |                 16.7 | 6 / 37                 |
| ('B-swap', 'to its large side')            |   66   |  66   |                  0   | 63 / 8                 |
| ('B-swap', "to low twin's small side")     |   66.7 |  78   |                 11.3 | 8 / 63                 |

**phi-4 | cot**

|                                            |   high |   low |   gap_low_minus_high | M_steered low / high   |
|:-------------------------------------------|-------:|------:|---------------------:|:-----------------------|
| ('A-balanced', 'to its large side')        |   30   |  34   |                  4   | 68 / 36                |
| ('A-balanced', "to low twin's small side") |   34   |  40.7 |                  6.7 | 6 / 37                 |
| ('B-swap', 'to its large side')            |   33.3 |  30   |                 -3.3 | 63 / 8                 |
| ('B-swap', "to low twin's small side")     |   35.3 |  66.7 |                 31.3 | 8 / 63                 |

## Compliance (% of responses whose working mentions the instructed side's IDs first)

| cell                                 |   customers |   products |
|:-------------------------------------|------------:|-----------:|
| Phi-4-reasoning | cot                |        97.2 |       92.2 |
| Qwen2.5-72B-Instruct-AWQ | cot       |       100   |      100   |
| Qwen3-32B-AWQ | cot                  |       100   |       99.7 |
| gemma-3-27b-it-quantized.w4a16 | cot |       100   |      100   |
| llama-3.3-70b-instruct-awq | cot     |       100   |      100   |
| phi-4 | cot                          |       100   |      100   |

## Median output tokens: instructed plan is the best plan (True) or not (False)

| cell                                 |   False |   True |
|:-------------------------------------|--------:|-------:|
| Phi-4-reasoning | cot                |    5468 |   4086 |
| Qwen2.5-72B-Instruct-AWQ | cot       |    1450 |    662 |
| Qwen3-32B-AWQ | cot                  |    5559 |   4016 |
| gemma-3-27b-it-quantized.w4a16 | cot |    1088 |    452 |
| llama-3.3-70b-instruct-awq | cot     |     879 |    528 |
| phi-4 | cot                          |     772 |    481 |

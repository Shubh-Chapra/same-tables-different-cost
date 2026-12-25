# Materialization

600 instances; conditions full (existing step-by-step runs), pushdown, random; 10800 responses.

## Within-instance contrasts (OR of a correct answer; CI and p from resampling whole pairs)

| models        | contrast           |    OR |   ci_lo |   ci_hi |   p_boot |   informative |
|:--------------|:-------------------|------:|--------:|--------:|---------:|--------------:|
| all models    | pushdown vs full   |  8.36 |   7.09  |   10.1  |    0.001 |          1376 |
| all models    | pushdown vs random |  1.05 |   0.882 |    1.26 |    0.578 |           521 |
| all models    | random vs full     |  8.32 |   6.94  |   10.1  |    0.001 |          1361 |
| non-reasoning | pushdown vs full   |  8.13 |   6.78  |    9.92 |    0.001 |          1187 |
| non-reasoning | pushdown vs random |  1.05 |   0.88  |    1.26 |    0.654 |           485 |
| non-reasoning | random vs full     |  8.05 |   6.58  |    9.96 |    0.001 |          1176 |
| reasoning     | pushdown vs full   | 10.1  |   6.5   |   18.1  |    0.001 |           189 |
| reasoning     | pushdown vs random |  1.12 |   0.55  |    2.3  |    0.794 |            36 |
| reasoning     | random vs full     | 10.6  |   6.69  |   19.4  |    0.001 |           185 |

## Accuracy (%) by model and condition

| cell                           |   full |   pushdown |   random |
|:-------------------------------|-------:|-----------:|---------:|
| Phi-4-reasoning                |   92   |       97.8 |     98.3 |
| Qwen2.5-72B-Instruct-AWQ       |   34.8 |       77.8 |     74   |
| Qwen3-32B-AWQ                  |   79.2 |       99.2 |     98.3 |
| gemma-3-27b-it-quantized.w4a16 |   47.7 |       86.2 |     87.3 |
| llama-3.3-70b-instruct-awq     |   62.2 |       92.7 |     94   |
| phi-4                          |   40   |       82.5 |     82   |

## Twin gaps (points), all models

|                            |   high |   low |   gap |
|:---------------------------|-------:|------:|------:|
| ('A-balanced', 'full')     |   53.9 |  58.8 |   4.9 |
| ('A-balanced', 'pushdown') |   82.2 |  92.8 |  10.6 |
| ('A-balanced', 'random')   |   78.2 |  93   |  14.8 |
| ('B-swap', 'full')         |   56.9 |  67.7 |  10.8 |
| ('B-swap', 'pushdown')     |   92.3 |  90.1 |  -2.2 |
| ('B-swap', 'random')       |   91.3 |  93.4 |   2.1 |

## Twin gaps (points), non-reasoning

|                            |   high |   low |   gap |
|:---------------------------|-------:|------:|------:|
| ('A-balanced', 'full')     |   41.7 |  44.7 |   3   |
| ('A-balanced', 'pushdown') |   74   |  89.8 |  15.8 |
| ('A-balanced', 'random')   |   68.8 |  90.2 |  21.3 |
| ('B-swap', 'full')         |   41.2 |  57.2 |  16   |
| ('B-swap', 'pushdown')     |   89.2 |  86.2 |  -3   |
| ('B-swap', 'random')       |   87.7 |  90.7 |   3   |

## Twin gaps (points), reasoning

|                            |   high |   low |   gap |
|:---------------------------|-------:|------:|------:|
| ('A-balanced', 'full')     |   78.3 |  87   |   8.7 |
| ('A-balanced', 'pushdown') |   98.7 |  98.7 |   0   |
| ('A-balanced', 'random')   |   97   |  98.7 |   1.7 |
| ('B-swap', 'full')         |   88.3 |  88.7 |   0.3 |
| ('B-swap', 'pushdown')     |   98.7 |  98   |  -0.7 |
| ('B-swap', 'random')       |   98.7 |  99   |   0.3 |

## Median output tokens

| cell                           |   full |   pushdown |   random |
|:-------------------------------|-------:|-----------:|---------:|
| Phi-4-reasoning                |   4614 |       2180 |     2140 |
| Qwen2.5-72B-Instruct-AWQ       |    680 |        436 |      440 |
| Qwen3-32B-AWQ                  |   4718 |       1550 |     1643 |
| gemma-3-27b-it-quantized.w4a16 |    510 |        391 |      412 |
| llama-3.3-70b-instruct-awq     |    686 |        402 |      416 |
| phi-4                          |    626 |        475 |      475 |

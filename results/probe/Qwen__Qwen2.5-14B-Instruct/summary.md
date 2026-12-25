# Probing: results/probe/Qwen__Qwen2.5-14B-Instruct

Out-of-fold AUC of linear probes at the last token of each order row (question-first prompt). `control` is a random bit of the order ID (selectivity baseline); layer 0 is the embedding baseline.

## AUC by layer and label

|   layer | label   |   auc_all |   auc_low |   auc_high |
|--------:|:--------|----------:|----------:|-----------:|
|       0 | c       |     0.496 |     0.502 |      0.492 |
|       0 | p       |     0.504 |     0.500 |      0.507 |
|       0 | both    |     0.504 |     0.505 |      0.502 |
|       0 | control |     0.508 |     0.508 |      0.508 |
|       6 | c       |     0.522 |     0.482 |      0.547 |
|       6 | p       |     0.532 |     0.519 |      0.543 |
|       6 | both    |     0.614 |     0.695 |      0.533 |
|       6 | control |     0.983 |     0.983 |      0.983 |
|      12 | c       |     0.575 |     0.541 |      0.602 |
|      12 | p       |     0.578 |     0.547 |      0.606 |
|      12 | both    |     0.676 |     0.790 |      0.560 |
|      12 | control |     0.979 |     0.979 |      0.979 |
|      18 | c       |     0.624 |     0.519 |      0.678 |
|      18 | p       |     0.628 |     0.553 |      0.660 |
|      18 | both    |     0.751 |     0.801 |      0.703 |
|      18 | control |     0.950 |     0.950 |      0.950 |
|      24 | c       |     0.740 |     0.640 |      0.782 |
|      24 | p       |     0.724 |     0.628 |      0.758 |
|      24 | both    |     0.861 |     0.890 |      0.831 |
|      24 | control |     0.886 |     0.885 |      0.887 |
|      30 | c       |     0.978 |     0.974 |      0.977 |
|      30 | p       |     0.950 |     0.931 |      0.952 |
|      30 | both    |     0.986 |     0.991 |      0.978 |
|      30 | control |     0.807 |     0.808 |      0.807 |
|      36 | c       |     0.984 |     0.984 |      0.981 |
|      36 | p       |     0.953 |     0.944 |      0.948 |
|      36 | both    |     0.987 |     0.993 |      0.979 |
|      36 | control |     0.961 |     0.961 |      0.961 |
|      42 | c       |     0.975 |     0.979 |      0.967 |
|      42 | p       |     0.937 |     0.930 |      0.927 |
|      42 | both    |     0.983 |     0.990 |      0.973 |
|      42 | control |     0.974 |     0.973 |      0.974 |
|      48 | c       |     0.962 |     0.971 |      0.946 |
|      48 | p       |     0.916 |     0.917 |      0.893 |
|      48 | both    |     0.979 |     0.988 |      0.967 |
|      48 | control |     0.964 |     0.964 |      0.964 |

Best layer per label: {'c': 36, 'p': 36, 'both': 36, 'control': 6}

## Per-instance AUC at the best join-probe layer, low vs high twin (paired over pairs)

| label   |   layer | set        |   pairs |   auc_low |   auc_high |   diff_low_minus_high |   wilcoxon_p |
|:--------|--------:|:-----------|--------:|----------:|-----------:|----------------------:|-------------:|
| both    |      36 | a_balanced |     150 |     0.986 |      0.982 |                 0.004 |        0.128 |
| both    |      36 | pilot      |     200 |     0.998 |      0.981 |                 0.016 |        0.000 |
| both    |      36 | all        |     350 |     0.993 |      0.982 |                 0.011 |        0.000 |
| c       |      36 | a_balanced |     150 |     0.982 |      0.985 |                -0.003 |        0.328 |
| c       |      36 | pilot      |     200 |     0.986 |      0.985 |                 0.001 |        0.000 |
| c       |      36 | all        |     350 |     0.984 |      0.985 |                -0.001 |        0.000 |
| p       |      36 | a_balanced |     150 |     0.954 |      0.940 |                 0.013 |        0.017 |
| p       |      36 | pilot      |     200 |     0.971 |      0.964 |                 0.007 |        0.000 |
| p       |      36 | all        |     350 |     0.964 |      0.954 |                 0.010 |        0.000 |

## Join-probe score by row kind and twin

| twin   | kind      |   mean |   size |
|:-------|:----------|-------:|-------:|
| high   | join row  |  2.711 |    950 |
| high   | near-miss | -4.504 |  31423 |
| high   | no match  | -7.067 |   9627 |
| low    | join row  |  4.477 |    950 |
| low    | near-miss | -4.317 |  11512 |
| low    | no match  | -7.470 |  29538 |

Share of near-miss rows (one filter only) scored above the weakest true join row, by set and twin (primary: a_balanced, where near-miss counts are equal across twins):

| set        |   high |   low |
|:-----------|-------:|------:|
| a_balanced |  0.062 | 0.051 |
| pilot      |  0.039 | 0.055 |

## Direct-answer accuracy on the probing prompt

| set        |   high |   low |
|:-----------|-------:|------:|
| a_balanced |  0.093 | 0.080 |
| pilot      |  0.045 | 0.125 |

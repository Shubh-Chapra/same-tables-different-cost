# Probing: results/probe/Qwen__Qwen2.5-7B-Instruct

Out-of-fold AUC of linear probes at the last token of each order row (question-first prompt). `control` is a random bit of the order ID (selectivity baseline); layer 0 is the embedding baseline.

## AUC by layer and label

|   layer | label   |   auc_all |   auc_low |   auc_high |
|--------:|:--------|----------:|----------:|-----------:|
|       0 | c       |     0.496 |     0.502 |      0.492 |
|       0 | p       |     0.503 |     0.504 |      0.504 |
|       0 | both    |     0.504 |     0.505 |      0.502 |
|       0 | control |     0.508 |     0.508 |      0.508 |
|       4 | c       |     0.552 |     0.529 |      0.568 |
|       4 | p       |     0.556 |     0.538 |      0.573 |
|       4 | both    |     0.638 |     0.748 |      0.528 |
|       4 | control |     0.964 |     0.964 |      0.964 |
|       7 | c       |     0.592 |     0.523 |      0.636 |
|       7 | p       |     0.605 |     0.548 |      0.636 |
|       7 | both    |     0.714 |     0.816 |      0.613 |
|       7 | control |     0.944 |     0.944 |      0.943 |
|      10 | c       |     0.611 |     0.508 |      0.665 |
|      10 | p       |     0.625 |     0.550 |      0.658 |
|      10 | both    |     0.732 |     0.809 |      0.655 |
|      10 | control |     0.930 |     0.930 |      0.930 |
|      14 | c       |     0.638 |     0.520 |      0.694 |
|      14 | p       |     0.636 |     0.544 |      0.671 |
|      14 | both    |     0.754 |     0.802 |      0.708 |
|      14 | control |     0.900 |     0.901 |      0.900 |
|      18 | c       |     0.769 |     0.707 |      0.795 |
|      18 | p       |     0.815 |     0.777 |      0.823 |
|      18 | both    |     0.922 |     0.952 |      0.890 |
|      18 | control |     0.819 |     0.818 |      0.819 |
|      21 | c       |     0.901 |     0.897 |      0.883 |
|      21 | p       |     0.881 |     0.853 |      0.873 |
|      21 | both    |     0.962 |     0.979 |      0.941 |
|      21 | control |     0.825 |     0.829 |      0.822 |
|      24 | c       |     0.880 |     0.889 |      0.845 |
|      24 | p       |     0.851 |     0.835 |      0.828 |
|      24 | both    |     0.954 |     0.975 |      0.929 |
|      24 | control |     0.994 |     0.994 |      0.994 |
|      28 | c       |     0.855 |     0.874 |      0.804 |
|      28 | p       |     0.828 |     0.817 |      0.790 |
|      28 | both    |     0.946 |     0.971 |      0.913 |
|      28 | control |     0.996 |     0.996 |      0.996 |

Best layer per label: {'c': 21, 'p': 21, 'both': 21, 'control': 28}

## Per-instance AUC at the best join-probe layer, low vs high twin (paired over pairs)

| label   |   layer | set        |   pairs |   auc_low |   auc_high |   diff_low_minus_high |   wilcoxon_p |
|:--------|--------:|:-----------|--------:|----------:|-----------:|----------------------:|-------------:|
| both    |      21 | a_balanced |     150 |     0.959 |      0.951 |                 0.008 |        0.230 |
| both    |      21 | pilot      |     200 |     0.994 |      0.942 |                 0.052 |        0.000 |
| both    |      21 | all        |     350 |     0.979 |      0.946 |                 0.033 |        0.000 |
| c       |      21 | a_balanced |     150 |     0.903 |      0.873 |                 0.030 |        0.000 |
| c       |      21 | pilot      |     200 |     0.940 |      0.901 |                 0.039 |        0.000 |
| c       |      21 | all        |     350 |     0.925 |      0.889 |                 0.035 |        0.000 |
| p       |      21 | a_balanced |     150 |     0.882 |      0.855 |                 0.026 |        0.003 |
| p       |      21 | pilot      |     200 |     0.923 |      0.896 |                 0.027 |        0.000 |
| p       |      21 | all        |     350 |     0.905 |      0.879 |                 0.027 |        0.000 |

## Join-probe score by row kind and twin

| twin   | kind      |   mean |   size |
|:-------|:----------|-------:|-------:|
| high   | join row  |  1.859 |    950 |
| high   | near-miss | -3.437 |  31423 |
| high   | no match  | -5.242 |   9627 |
| low    | join row  |  3.522 |    950 |
| low    | near-miss | -3.290 |  11512 |
| low    | no match  | -5.441 |  29538 |

Share of near-miss rows (one filter only) scored above the weakest true join row, by set and twin (primary: a_balanced, where near-miss counts are equal across twins):

| set        |   high |   low |
|:-----------|-------:|------:|
| a_balanced |  0.141 | 0.104 |
| pilot      |  0.113 | 0.134 |

## Direct-answer accuracy on the probing prompt

| set        |   high |   low |
|:-----------|-------:|------:|
| a_balanced |  0.133 | 0.120 |
| pilot      |  0.050 | 0.095 |

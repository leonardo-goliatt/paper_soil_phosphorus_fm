# Phosphorus benchmark summary

Fits: 180. Metric: R2 on log1p target, mean over runs.

|                                                      |   dummy |   elasticnet |   knn |   svr |   tabicl |   xgb |
|:-----------------------------------------------------|--------:|-------------:|------:|------:|---------:|------:|
| ('core_totalp', 'labile_pi', 'reference')            |  -0.497 |        0.319 | 0.162 | 0.144 |    0.257 | 0.248 |
| ('core_totalp', 'labile_po', 'reference')            |  -0.692 |        0.5   | 0.402 | 0.521 |    0.531 | 0.505 |
| ('core_totalp', 'moderately_labile_pi', 'reference') |  -0.517 |        0.187 | 0.168 | 0.391 |    0.401 | 0.319 |
| ('core_totalp', 'moderately_labile_po', 'reference') |  -0.608 |        0.543 | 0.537 | 0.629 |    0.659 | 0.672 |
| ('core_totalp', 'occluded_p', 'reference')           |  -0.302 |        0.268 | 0.043 | 0.093 |    0.448 | 0.361 |
| ('core_totalp', 'primary_mineral_p', 'reference')    |  -1.385 |        0.576 | 0.474 | 0.513 |    0.492 | 0.32  |

## Paired deltas, TabICL minus baseline

| feature_set   | target               | split     | baseline   |   n_pairs |   mean_delta_r2_log1p |   median_delta_r2_log1p |   ci95_low |   ci95_high |   wins |   wilcoxon_p |
|:--------------|:---------------------|:----------|:-----------|----------:|----------------------:|------------------------:|-----------:|------------:|-------:|-------------:|
| core_totalp   | labile_pi            | reference | dummy      |         5 |                 0.754 |                   0.635 |      0.487 |       1.12  |      5 |          nan |
| core_totalp   | labile_po            | reference | dummy      |         5 |                 1.223 |                   1.051 |      0.738 |       1.838 |      5 |          nan |
| core_totalp   | moderately_labile_pi | reference | dummy      |         5 |                 0.918 |                   0.725 |      0.593 |       1.272 |      5 |          nan |
| core_totalp   | moderately_labile_po | reference | dummy      |         5 |                 1.268 |                   1.237 |      0.888 |       1.647 |      5 |          nan |
| core_totalp   | occluded_p           | reference | dummy      |         5 |                 0.75  |                   0.815 |      0.602 |       0.848 |      5 |          nan |
| core_totalp   | primary_mineral_p    | reference | dummy      |         5 |                 1.877 |                   1.128 |      0.876 |       2.878 |      5 |          nan |
| core_totalp   | labile_pi            | reference | elasticnet |         5 |                -0.062 |                  -0.009 |     -0.193 |       0.049 |      2 |          nan |
| core_totalp   | labile_po            | reference | elasticnet |         5 |                 0.032 |                   0.016 |     -0.016 |       0.091 |      3 |          nan |
| core_totalp   | moderately_labile_pi | reference | elasticnet |         5 |                 0.214 |                   0.141 |      0.12  |       0.32  |      5 |          nan |
| core_totalp   | moderately_labile_po | reference | elasticnet |         5 |                 0.116 |                   0.127 |      0.081 |       0.141 |      5 |          nan |
| core_totalp   | occluded_p           | reference | elasticnet |         5 |                 0.18  |                   0.18  |      0.044 |       0.288 |      4 |          nan |
| core_totalp   | primary_mineral_p    | reference | elasticnet |         5 |                -0.084 |                  -0.051 |     -0.155 |      -0.023 |      1 |          nan |
| core_totalp   | labile_pi            | reference | knn        |         5 |                 0.095 |                   0.09  |      0.046 |       0.145 |      5 |          nan |
| core_totalp   | labile_po            | reference | knn        |         5 |                 0.129 |                   0.095 |      0.087 |       0.18  |      5 |          nan |
| core_totalp   | moderately_labile_pi | reference | knn        |         5 |                 0.232 |                   0.191 |      0.114 |       0.351 |      5 |          nan |
| core_totalp   | moderately_labile_po | reference | knn        |         5 |                 0.123 |                   0.096 |      0.072 |       0.2   |      5 |          nan |
| core_totalp   | occluded_p           | reference | knn        |         5 |                 0.406 |                   0.366 |      0.294 |       0.536 |      5 |          nan |
| core_totalp   | primary_mineral_p    | reference | knn        |         5 |                 0.018 |                   0.01  |     -0.079 |       0.108 |      3 |          nan |
| core_totalp   | labile_pi            | reference | svr        |         5 |                 0.113 |                   0.012 |     -0.034 |       0.3   |      3 |          nan |
| core_totalp   | labile_po            | reference | svr        |         5 |                 0.01  |                   0.034 |     -0.041 |       0.06  |      3 |          nan |
| core_totalp   | moderately_labile_pi | reference | svr        |         5 |                 0.01  |                   0.011 |     -0.03  |       0.058 |      3 |          nan |
| core_totalp   | moderately_labile_po | reference | svr        |         5 |                 0.03  |                   0.047 |     -0.019 |       0.071 |      4 |          nan |
| core_totalp   | occluded_p           | reference | svr        |         5 |                 0.356 |                   0.248 |      0.131 |       0.69  |      5 |          nan |
| core_totalp   | primary_mineral_p    | reference | svr        |         5 |                -0.021 |                  -0.052 |     -0.139 |       0.108 |      2 |          nan |
| core_totalp   | labile_pi            | reference | xgb        |         5 |                 0.009 |                   0.014 |     -0.058 |       0.074 |      3 |          nan |
| core_totalp   | labile_po            | reference | xgb        |         5 |                 0.026 |                   0.021 |     -0.003 |       0.064 |      4 |          nan |
| core_totalp   | moderately_labile_pi | reference | xgb        |         5 |                 0.082 |                   0.096 |      0.015 |       0.15  |      4 |          nan |
| core_totalp   | moderately_labile_po | reference | xgb        |         5 |                -0.012 |                   0.003 |     -0.078 |       0.032 |      3 |          nan |
| core_totalp   | occluded_p           | reference | xgb        |         5 |                 0.087 |                   0.106 |      0.045 |       0.129 |      5 |          nan |
| core_totalp   | primary_mineral_p    | reference | xgb        |         5 |                 0.172 |                   0.237 |      0.07  |       0.257 |      4 |          nan |

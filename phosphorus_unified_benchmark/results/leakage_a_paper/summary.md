# Phosphorus benchmark summary

Fits: 180. Metric: R2 on log1p target, mean over runs.

|                                                      |   dummy |   elasticnet |    knn |    svr |   tabicl |    xgb |
|:-----------------------------------------------------|--------:|-------------:|-------:|-------:|---------:|-------:|
| ('core_common', 'labile_pi', 'reference')            |  -0.497 |        0.236 |  0.088 |  0.163 |    0.048 |  0.166 |
| ('core_common', 'labile_po', 'reference')            |  -0.692 |        0.3   |  0.251 |  0.332 |    0.327 |  0.312 |
| ('core_common', 'moderately_labile_pi', 'reference') |  -0.517 |       -0.103 | -0.01  |  0.248 |   -0.014 | -0.076 |
| ('core_common', 'moderately_labile_po', 'reference') |  -0.608 |        0.215 |  0.341 |  0.511 |    0.466 |  0.479 |
| ('core_common', 'occluded_p', 'reference')           |  -0.302 |       -0.114 | -0.231 | -0.157 |   -0.015 | -0.128 |
| ('core_common', 'primary_mineral_p', 'reference')    |  -1.385 |        0.5   |  0.417 |  0.5   |    0.43  |  0.414 |

## Paired deltas, TabICL minus baseline

| feature_set   | target               | split     | baseline   |   n_pairs |   mean_delta_r2_log1p |   median_delta_r2_log1p |   ci95_low |   ci95_high |   wins |   wilcoxon_p |
|:--------------|:---------------------|:----------|:-----------|----------:|----------------------:|------------------------:|-----------:|------------:|-------:|-------------:|
| core_common   | labile_pi            | reference | dummy      |         5 |                 0.546 |                   0.417 |      0.308 |       0.826 |      5 |          nan |
| core_common   | labile_po            | reference | dummy      |         5 |                 1.018 |                   0.817 |      0.515 |       1.649 |      5 |          nan |
| core_common   | moderately_labile_pi | reference | dummy      |         5 |                 0.504 |                   0.858 |      0.028 |       0.962 |      3 |          nan |
| core_common   | moderately_labile_po | reference | dummy      |         5 |                 1.075 |                   0.969 |      0.709 |       1.451 |      5 |          nan |
| core_common   | occluded_p           | reference | dummy      |         5 |                 0.287 |                   0.244 |      0.052 |       0.609 |      5 |          nan |
| core_common   | primary_mineral_p    | reference | dummy      |         5 |                 1.815 |                   1.022 |      0.74  |       2.89  |      5 |          nan |
| core_common   | labile_pi            | reference | elasticnet |         5 |                -0.187 |                  -0.21  |     -0.381 |      -0.013 |      2 |          nan |
| core_common   | labile_po            | reference | elasticnet |         5 |                 0.027 |                  -0.001 |     -0.031 |       0.115 |      2 |          nan |
| core_common   | moderately_labile_pi | reference | elasticnet |         5 |                 0.09  |                   0.261 |     -0.202 |       0.323 |      3 |          nan |
| core_common   | moderately_labile_po | reference | elasticnet |         5 |                 0.252 |                   0.263 |      0.21  |       0.294 |      5 |          nan |
| core_common   | occluded_p           | reference | elasticnet |         5 |                 0.1   |                   0.027 |     -0.026 |       0.301 |      4 |          nan |
| core_common   | primary_mineral_p    | reference | elasticnet |         5 |                -0.07  |                  -0.06  |     -0.136 |      -0.024 |      1 |          nan |
| core_common   | labile_pi            | reference | knn        |         5 |                -0.039 |                   0.009 |     -0.149 |       0.061 |      3 |          nan |
| core_common   | labile_po            | reference | knn        |         5 |                 0.076 |                   0.085 |      0.001 |       0.137 |      4 |          nan |
| core_common   | moderately_labile_pi | reference | knn        |         5 |                -0.003 |                   0.092 |     -0.295 |       0.255 |      3 |          nan |
| core_common   | moderately_labile_po | reference | knn        |         5 |                 0.126 |                   0.104 |      0.1   |       0.161 |      5 |          nan |
| core_common   | occluded_p           | reference | knn        |         5 |                 0.216 |                   0.257 |      0.04  |       0.395 |      4 |          nan |
| core_common   | primary_mineral_p    | reference | knn        |         5 |                 0.013 |                  -0.002 |     -0.028 |       0.066 |      2 |          nan |
| core_common   | labile_pi            | reference | svr        |         5 |                -0.115 |                   0.007 |     -0.369 |       0.082 |      3 |          nan |
| core_common   | labile_po            | reference | svr        |         5 |                -0.005 |                  -0.036 |     -0.063 |       0.061 |      2 |          nan |
| core_common   | moderately_labile_pi | reference | svr        |         5 |                -0.261 |                  -0.311 |     -0.454 |      -0.042 |      1 |          nan |
| core_common   | moderately_labile_po | reference | svr        |         5 |                -0.044 |                  -0.045 |     -0.081 |      -0.008 |      1 |          nan |
| core_common   | occluded_p           | reference | svr        |         5 |                 0.142 |                   0.083 |     -0.009 |       0.346 |      3 |          nan |
| core_common   | primary_mineral_p    | reference | svr        |         5 |                -0.07  |                  -0.064 |     -0.132 |      -0.012 |      1 |          nan |
| core_common   | labile_pi            | reference | xgb        |         5 |                -0.117 |                  -0.132 |     -0.204 |      -0.03  |      0 |          nan |
| core_common   | labile_po            | reference | xgb        |         5 |                 0.014 |                   0.021 |     -0.049 |       0.077 |      3 |          nan |
| core_common   | moderately_labile_pi | reference | xgb        |         5 |                 0.063 |                   0.069 |     -0.121 |       0.22  |      3 |          nan |
| core_common   | moderately_labile_po | reference | xgb        |         5 |                -0.012 |                  -0.052 |     -0.091 |       0.07  |      2 |          nan |
| core_common   | occluded_p           | reference | xgb        |         5 |                 0.113 |                   0.112 |     -0.025 |       0.25  |      4 |          nan |
| core_common   | primary_mineral_p    | reference | xgb        |         5 |                 0.016 |                  -0.015 |     -0.03  |       0.072 |      2 |          nan |

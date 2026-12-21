# Phosphorus benchmark summary

Fits: 180. Metric: R2 on log1p target, mean over runs.

|                                                   |   dummy |   elasticnet |   knn |   svr |   tabicl |   xgb |
|:--------------------------------------------------|--------:|-------------:|------:|------:|---------:|------:|
| ('core_common', 'labile_pi', 'random')            |  -0.212 |        0.32  | 0.396 | 0.316 |    0.612 | 0.418 |
| ('core_common', 'labile_po', 'random')            |  -0.369 |        0.393 | 0.502 | 0.42  |    0.605 | 0.533 |
| ('core_common', 'moderately_labile_pi', 'random') |  -0.293 |        0.107 | 0.353 | 0.328 |    0.524 | 0.451 |
| ('core_common', 'moderately_labile_po', 'random') |  -0.352 |        0.34  | 0.609 | 0.582 |    0.702 | 0.641 |
| ('core_common', 'occluded_p', 'random')           |  -0.173 |        0.038 | 0.294 | 0.269 |    0.61  | 0.4   |
| ('core_common', 'primary_mineral_p', 'random')    |  -0.538 |        0.586 | 0.545 | 0.588 |    0.764 | 0.683 |

## Paired deltas, TabICL minus baseline

| feature_set   | target               | split   | baseline   |   n_pairs |   mean_delta_r2_log1p |   median_delta_r2_log1p |   ci95_low |   ci95_high |   wins |   wilcoxon_p |
|:--------------|:---------------------|:--------|:-----------|----------:|----------------------:|------------------------:|-----------:|------------:|-------:|-------------:|
| core_common   | labile_pi            | random  | dummy      |         5 |                 0.823 |                   0.855 |      0.741 |       0.905 |      5 |          nan |
| core_common   | labile_po            | random  | dummy      |         5 |                 0.974 |                   1.038 |      0.831 |       1.082 |      5 |          nan |
| core_common   | moderately_labile_pi | random  | dummy      |         5 |                 0.817 |                   0.827 |      0.684 |       0.95  |      5 |          nan |
| core_common   | moderately_labile_po | random  | dummy      |         5 |                 1.055 |                   1.094 |      0.881 |       1.229 |      5 |          nan |
| core_common   | occluded_p           | random  | dummy      |         5 |                 0.782 |                   0.777 |      0.674 |       0.901 |      5 |          nan |
| core_common   | primary_mineral_p    | random  | dummy      |         5 |                 1.302 |                   1.335 |      1.264 |       1.34  |      5 |          nan |
| core_common   | labile_pi            | random  | elasticnet |         5 |                 0.291 |                   0.282 |      0.259 |       0.324 |      5 |          nan |
| core_common   | labile_po            | random  | elasticnet |         5 |                 0.212 |                   0.218 |      0.15  |       0.287 |      5 |          nan |
| core_common   | moderately_labile_pi | random  | elasticnet |         5 |                 0.417 |                   0.396 |      0.388 |       0.455 |      5 |          nan |
| core_common   | moderately_labile_po | random  | elasticnet |         5 |                 0.362 |                   0.372 |      0.335 |       0.38  |      5 |          nan |
| core_common   | occluded_p           | random  | elasticnet |         5 |                 0.571 |                   0.58  |      0.53  |       0.612 |      5 |          nan |
| core_common   | primary_mineral_p    | random  | elasticnet |         5 |                 0.178 |                   0.181 |      0.157 |       0.202 |      5 |          nan |
| core_common   | labile_pi            | random  | knn        |         5 |                 0.216 |                   0.196 |      0.153 |       0.289 |      5 |          nan |
| core_common   | labile_po            | random  | knn        |         5 |                 0.102 |                   0.103 |      0.079 |       0.121 |      5 |          nan |
| core_common   | moderately_labile_pi | random  | knn        |         5 |                 0.171 |                   0.169 |      0.131 |       0.209 |      5 |          nan |
| core_common   | moderately_labile_po | random  | knn        |         5 |                 0.093 |                   0.1   |      0.054 |       0.132 |      5 |          nan |
| core_common   | occluded_p           | random  | knn        |         5 |                 0.316 |                   0.3   |      0.233 |       0.405 |      5 |          nan |
| core_common   | primary_mineral_p    | random  | knn        |         5 |                 0.219 |                   0.209 |      0.168 |       0.277 |      5 |          nan |
| core_common   | labile_pi            | random  | svr        |         5 |                 0.296 |                   0.275 |      0.265 |       0.335 |      5 |          nan |
| core_common   | labile_po            | random  | svr        |         5 |                 0.185 |                   0.191 |      0.134 |       0.228 |      5 |          nan |
| core_common   | moderately_labile_pi | random  | svr        |         5 |                 0.196 |                   0.201 |      0.183 |       0.205 |      5 |          nan |
| core_common   | moderately_labile_po | random  | svr        |         5 |                 0.12  |                   0.118 |      0.078 |       0.169 |      5 |          nan |
| core_common   | occluded_p           | random  | svr        |         5 |                 0.341 |                   0.332 |      0.245 |       0.45  |      5 |          nan |
| core_common   | primary_mineral_p    | random  | svr        |         5 |                 0.177 |                   0.169 |      0.146 |       0.212 |      5 |          nan |
| core_common   | labile_pi            | random  | xgb        |         5 |                 0.194 |                   0.208 |      0.156 |       0.226 |      5 |          nan |
| core_common   | labile_po            | random  | xgb        |         5 |                 0.072 |                   0.074 |      0.057 |       0.085 |      5 |          nan |
| core_common   | moderately_labile_pi | random  | xgb        |         5 |                 0.073 |                   0.061 |      0.035 |       0.115 |      5 |          nan |
| core_common   | moderately_labile_po | random  | xgb        |         5 |                 0.061 |                   0.05  |      0.041 |       0.083 |      5 |          nan |
| core_common   | occluded_p           | random  | xgb        |         5 |                 0.21  |                   0.188 |      0.115 |       0.317 |      5 |          nan |
| core_common   | primary_mineral_p    | random  | xgb        |         5 |                 0.081 |                   0.069 |      0.062 |       0.106 |      5 |          nan |

# Phosphorus benchmark summary

Fits: 180. Metric: R2 on log1p target, mean over runs.

|                                                   |   dummy |   elasticnet |   knn |   svr |   tabicl |   xgb |
|:--------------------------------------------------|--------:|-------------:|------:|------:|---------:|------:|
| ('core_totalp', 'labile_pi', 'random')            |  -0.212 |        0.44  | 0.51  | 0.435 |    0.728 | 0.608 |
| ('core_totalp', 'labile_po', 'random')            |  -0.369 |        0.529 | 0.596 | 0.535 |    0.673 | 0.641 |
| ('core_totalp', 'moderately_labile_pi', 'random') |  -0.293 |        0.43  | 0.581 | 0.594 |    0.761 | 0.715 |
| ('core_totalp', 'moderately_labile_po', 'random') |  -0.352 |        0.636 | 0.78  | 0.768 |    0.849 | 0.806 |
| ('core_totalp', 'occluded_p', 'random')           |  -0.173 |        0.409 | 0.638 | 0.522 |    0.824 | 0.799 |
| ('core_totalp', 'primary_mineral_p', 'random')    |  -0.538 |        0.643 | 0.62  | 0.653 |    0.827 | 0.736 |

## Paired deltas, TabICL minus baseline

| feature_set   | target               | split   | baseline   |   n_pairs |   mean_delta_r2_log1p |   median_delta_r2_log1p |   ci95_low |   ci95_high |   wins |   wilcoxon_p |
|:--------------|:---------------------|:--------|:-----------|----------:|----------------------:|------------------------:|-----------:|------------:|-------:|-------------:|
| core_totalp   | labile_pi            | random  | dummy      |         5 |                 0.939 |                   0.97  |      0.843 |       1.03  |      5 |          nan |
| core_totalp   | labile_po            | random  | dummy      |         5 |                 1.042 |                   1.107 |      0.899 |       1.135 |      5 |          nan |
| core_totalp   | moderately_labile_pi | random  | dummy      |         5 |                 1.054 |                   1.055 |      0.944 |       1.179 |      5 |          nan |
| core_totalp   | moderately_labile_po | random  | dummy      |         5 |                 1.201 |                   1.247 |      1.035 |       1.367 |      5 |          nan |
| core_totalp   | occluded_p           | random  | dummy      |         5 |                 0.997 |                   0.967 |      0.895 |       1.128 |      5 |          nan |
| core_totalp   | primary_mineral_p    | random  | dummy      |         5 |                 1.365 |                   1.381 |      1.314 |       1.398 |      5 |          nan |
| core_totalp   | labile_pi            | random  | elasticnet |         5 |                 0.288 |                   0.273 |      0.251 |       0.326 |      5 |          nan |
| core_totalp   | labile_po            | random  | elasticnet |         5 |                 0.144 |                   0.147 |      0.095 |       0.2   |      5 |          nan |
| core_totalp   | moderately_labile_pi | random  | elasticnet |         5 |                 0.331 |                   0.339 |      0.286 |       0.379 |      5 |          nan |
| core_totalp   | moderately_labile_po | random  | elasticnet |         5 |                 0.213 |                   0.21  |      0.179 |       0.247 |      5 |          nan |
| core_totalp   | occluded_p           | random  | elasticnet |         5 |                 0.415 |                   0.411 |      0.352 |       0.49  |      5 |          nan |
| core_totalp   | primary_mineral_p    | random  | elasticnet |         5 |                 0.184 |                   0.195 |      0.164 |       0.203 |      5 |          nan |
| core_totalp   | labile_pi            | random  | knn        |         5 |                 0.217 |                   0.218 |      0.184 |       0.25  |      5 |          nan |
| core_totalp   | labile_po            | random  | knn        |         5 |                 0.077 |                   0.071 |      0.062 |       0.092 |      5 |          nan |
| core_totalp   | moderately_labile_pi | random  | knn        |         5 |                 0.18  |                   0.189 |      0.13  |       0.231 |      5 |          nan |
| core_totalp   | moderately_labile_po | random  | knn        |         5 |                 0.069 |                   0.091 |      0.032 |       0.101 |      5 |          nan |
| core_totalp   | occluded_p           | random  | knn        |         5 |                 0.186 |                   0.188 |      0.164 |       0.21  |      5 |          nan |
| core_totalp   | primary_mineral_p    | random  | knn        |         5 |                 0.207 |                   0.204 |      0.185 |       0.229 |      5 |          nan |
| core_totalp   | labile_pi            | random  | svr        |         5 |                 0.293 |                   0.296 |      0.254 |       0.324 |      5 |          nan |
| core_totalp   | labile_po            | random  | svr        |         5 |                 0.138 |                   0.114 |      0.085 |       0.194 |      5 |          nan |
| core_totalp   | moderately_labile_pi | random  | svr        |         5 |                 0.167 |                   0.178 |      0.142 |       0.188 |      5 |          nan |
| core_totalp   | moderately_labile_po | random  | svr        |         5 |                 0.081 |                   0.065 |      0.061 |       0.109 |      5 |          nan |
| core_totalp   | occluded_p           | random  | svr        |         5 |                 0.302 |                   0.277 |      0.26  |       0.361 |      5 |          nan |
| core_totalp   | primary_mineral_p    | random  | svr        |         5 |                 0.174 |                   0.179 |      0.148 |       0.196 |      5 |          nan |
| core_totalp   | labile_pi            | random  | xgb        |         5 |                 0.12  |                   0.119 |      0.095 |       0.145 |      5 |          nan |
| core_totalp   | labile_po            | random  | xgb        |         5 |                 0.032 |                   0.036 |      0.006 |       0.055 |      4 |          nan |
| core_totalp   | moderately_labile_pi | random  | xgb        |         5 |                 0.046 |                   0.042 |      0.019 |       0.073 |      5 |          nan |
| core_totalp   | moderately_labile_po | random  | xgb        |         5 |                 0.043 |                   0.049 |      0.033 |       0.053 |      5 |          nan |
| core_totalp   | occluded_p           | random  | xgb        |         5 |                 0.025 |                   0.032 |      0.002 |       0.042 |      4 |          nan |
| core_totalp   | primary_mineral_p    | random  | xgb        |         5 |                 0.091 |                   0.11  |      0.05  |       0.132 |      5 |          nan |

# He et al. (2023) paired replication

Declared 2026-12-21, before any run on this table.

## Question

Does the leakage dose measured on Hou et al. (2018) replicate on the
larger He et al. (2023) training table, and does TabICL beat their
random forest under their own design on identical rows and partitions?

## Data

Figshare doi:10.6084/m9.figshare.16988029. Training table 1,285 rows,
six Hedley pools complete, 11 predictors with gridded filling.
Reference, site and country recovered by matching to the raw table on
rounded coordinates, labile Pi and total P, all 1,285 rows matched,
231 references. Complete rows used: 1,263, 227 references, 515 sites,
68 countries. Same rows in every arm.

Encoding: weathering stage ordinal, biome one-hot seven columns, 17
numeric features with total P, 16 without. Every model sees the
identical matrix. He et al. used native factor handling in R
randomForest with 500 trees and mtry 3, 5-fold random cross-validation,
published variance explained per pool 62, 64, 60, 83, 76 and 82 percent,
macro 0.712. Exact numerical identity is not claimed.

## Arms, 5 repetitions, 30 HPO trials, 5 inner folds

- D, their design: he2023_11, random split.
- A, honest control: he2023_10_nototalp, grouped by reference.
- B, split dose: he2023_10_nototalp, random split.
- C, target dose: he2023_11, grouped by reference.

Models: dummy, ElasticNet, KNN, SVR, XGBoost, RandomForest,
ExtraTrees, TabICL fixed. One model per target, log1p target, paired
deltas by split hash, Holm correction, descriptive p-values under
repeated partitions.

## Reading rule

Primary: macro R2 log1p per arm and the dose decomposition D minus A,
B minus A, C minus A, interaction. TabICL against RF paired within
arm D answers the benchmark question. Arm A ranking answers the honest
generalization question. No arm, target or model selection after
seeing results.

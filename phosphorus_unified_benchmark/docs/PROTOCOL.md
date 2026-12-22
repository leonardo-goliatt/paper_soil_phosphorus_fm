# Paper: Tabular foundation models for soil phosphorus fractions

## Question
Can a tabular foundation model predict Hedley phosphorus fractions from cheap soil and climate descriptors, under leakage-safe grouped validation?

## Data
PANGAEA 10.1594/PANGAEA.883611, 802 samples, 98 references, 180 sites, 36 countries, lat/lon per sample.
Targets: Hedley P fractions, total P, organic and inorganic fractions.
Predictors: pH, TOC, TN, texture, bulk density, MAT, MAP, elevation, aridity.

## Protocol, inherited from pedotransfer paper
1. Duplicate audit on model space, exact duplicates removed, repeated predictor vectors grouped.
2. Grouped partitions by Reference and by Site, identical splits for every model, 70/30, 20 repetitions.
3. Models: TabICL fixed, ElasticNet, KNN, SVR, XGBoost with Bayesian HPO inside training fold. No MLP. Amendment 2026-12-21, after the leakage dose closed: RandomForest and ExtraTrees added as controls under the same HPO protocol, because random forest is the classical benchmark of He et al. 2023. They run into the existing result directories on identical splits via run_tree_controls.sh, dose arms first, then the primary core arm.
4. One model per target, rich JSON per fit, metrics R2, CCC, RMSE, MAE, cost.
5. Paired deltas, bootstrap intervals, Wilcoxon with Holm, Pareto accuracy against cost.
6. Ablations: expensive predictors removed, leakage dose with random against grouped splits, small-sample limit.
7. External transfer: leave-one-country-out and leave-one-reference-out.

## Risks
Missingness is heavy, DBD 123 of 802, texture about 330. Predictor set per target must be declared with denominators. Fraction definitions need mapping from PANGAEA parameter names before any claim.

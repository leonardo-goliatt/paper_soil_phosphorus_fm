# Leakage dose arm, predeclared 2026-12-21

Purpose: measure how many R2 points the permissive design buys, so the
gap between literature numbers near 0.6 and this paper's grouped
numbers becomes a measured quantity with a figure, instead of a
discussion paragraph.

## Design, 2 by 2

| Arm | Features | Split | Status |
|---|---|---|---|
| A | core | grouped by reference | primary arm, running |
| B | core | random rows | dose: split leakage |
| C | core + total_p | grouped by reference | dose: target leakage |
| D | core + total_p | random rows | dose: both, literature-like |

total_p is the sum of the Hedley fractions, the leading predictor in
He et al. (2023). Arms C and D exist to quantify inflation. No claim
about deployable prediction may cite them.

## Settings

Six primary targets, six models, 30 HPO trials, 5 inner folds, log1p
target, identical to the primary arm. Ten repetitions per dose arm,
seeds matching the first ten primary repetitions. Arm A reuses the
primary JSONs, first ten runs, no rerun.

Rows: core_totalp keeps the core rows with measured total_p. Target
denominators print from prepare_data.py and land in the manifest.
Comparisons across arms run on near-identical rows, exact denominators
declared per arm in the analysis.

## Reading rule, declared before running

Dose effect per target and model: mean log1p R2 of arm D minus arm A,
with B minus A and C minus A as the split and target components.
Report all six targets and all six models, no selection. If arm D
lands near 0.6 while arm A stays near 0.3, the manuscript states that
the literature number is reproduced only under target leakage plus
random splitting, with the measured decomposition. If arm D also stays
low, the manuscript states that cheap descriptors carry weak signal
for Hedley pools in this compilation under every design tested.

## Run, after the core reference stage finishes

```bash
cd phosphorus_unified_benchmark
bash run_leakage_dose.sh
```

Outputs: results/leakage_{b,c,d}_json and results/leakage_{b,c,d}_paper.
Estimated cost at the measured pace: 180 tasks, near 3 hours, XGBoost
dominant. Interrupted runs resume by JSON.

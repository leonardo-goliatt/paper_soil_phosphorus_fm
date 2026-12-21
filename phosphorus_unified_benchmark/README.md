# Unified phosphorus benchmark, v1

Mirror of `ptf_unified_benchmark` from the pedotransfer paper: canonical
processed data only, one loader, one runner, one analyzer, rich JSON
per fit, resume by skipping valid records.

## Layout

```text
data/raw/          phosphorus_883611.csv, countries_map.csv, immutable
data/processed/    phosphorus_core.csv, phosphorus_core_clay.csv,
                   phosphorus_core_tn_clay.csv, manifest.json
docs/              PROTOCOL.md, variable_dictionary.md, audit.md
prepare_data.py    raw to processed, mapping and corrections declared
check_data.py      duplicate, grouping and missingness audit
data_loader.py     canonical loader, per-target denominators
run_unified_phosphorus_benchmark.py
analyze_unified_phosphorus_benchmark.py
run_smoke_test.sh  run_complete.sh  requirements.txt
results/           audit output, JSON records, paper tables
```

## Feature sets and denominators

Rows complete on the feature set, targets filtered per task:

- `core`: pH, TOC, MAT, MAP, aridity, elevation, depth. 484 rows,
  60 references, target denominators 443 to 481.
- `core_clay`: core plus clay. 310 rows, 31 references.
- `core_tn_clay`: core plus TN and clay. 228 rows, 19 references.

Primary targets: labile_pi, labile_po, moderately_labile_pi,
moderately_labile_po, primary_mineral_p, occluded_p. Secondary:
total_p, organic_p_agg, requested with `--targets`.

## Models

Dummy training mean. ElasticNet, KNN, SVR, XGBoost with Bayesian HPO
(Optuna TPE, 30 trials) inside each outer training set, inner folds
grouped like the outer split. TabICL pretrained and fixed. No MLP.
One model per target, log1p target transform, metrics on original and
log1p scales, R2, RMSE, MAE, bias, Pearson r, CCC, timings.

## Splits

`--split reference` is the primary arm, GroupShuffleSplit 70/30 by
source publication, 20 repetitions, identical partitions for every
model. `--split site` groups by site, `--split loco` leaves one country
out, `--split random` exists only as the leakage-dose arm. Exact
repeated predictor vectors are unioned into the grouping, so identical
twins never straddle train and test.

## Run

```bash
cd phosphorus_unified_benchmark
pip install -r requirements.txt
bash run_smoke_test.sh
bash run_complete.sh
```

`DEVICE=cpu bash run_smoke_test.sh` when CUDA is unavailable. The
complete script runs reference, site and leave-one-country-out arms
and analyzes each into `results/<arm>_paper/`. Interrupted runs resume:
existing JSONs with matching config, data hash and split hash are
skipped. Do not mix configurations in one JSON directory.

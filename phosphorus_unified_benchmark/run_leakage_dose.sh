#!/usr/bin/env bash
# Leakage dose arm, design in docs/leakage_dose.md.
# All four arms run on the same rows per target: core_common holds the
# core features on exactly the rows where total_p is measured, so arm A
# is rerun here instead of reusing the primary JSONs, whose row set is
# larger. Arms A and C then share grouped partitions run by run, and
# arms B and D share random partitions run by run.
set -euo pipefail
cd "$(dirname "$0")"

python3 prepare_data.py
python3 check_data.py

# Arm A: core features on common rows, grouped by reference
python3 run_unified_phosphorus_benchmark.py \
  --feature-sets core_common \
  --split reference \
  --runs 5 --trials 30 --inner-folds 5 \
  --models dummy elasticnet knn svr xgb tabicl \
  --device "${DEVICE:-cuda}" \
  --out results/leakage_a_json
python3 analyze_unified_phosphorus_benchmark.py \
  --input results/leakage_a_json \
  --output results/leakage_a_paper

# Arm B: core features on common rows, random split
python3 run_unified_phosphorus_benchmark.py \
  --feature-sets core_common \
  --split random \
  --runs 5 --trials 30 --inner-folds 5 \
  --models dummy elasticnet knn svr xgb tabicl \
  --device "${DEVICE:-cuda}" \
  --out results/leakage_b_json
python3 analyze_unified_phosphorus_benchmark.py \
  --input results/leakage_b_json \
  --output results/leakage_b_paper

# Arm C: core plus total_p, grouped by reference
python3 run_unified_phosphorus_benchmark.py \
  --feature-sets core_totalp \
  --split reference \
  --runs 5 --trials 30 --inner-folds 5 \
  --models dummy elasticnet knn svr xgb tabicl \
  --device "${DEVICE:-cuda}" \
  --out results/leakage_c_json
python3 analyze_unified_phosphorus_benchmark.py \
  --input results/leakage_c_json \
  --output results/leakage_c_paper

# Arm D: core plus total_p, random split, literature-like design
python3 run_unified_phosphorus_benchmark.py \
  --feature-sets core_totalp \
  --split random \
  --runs 5 --trials 30 --inner-folds 5 \
  --models dummy elasticnet knn svr xgb tabicl \
  --device "${DEVICE:-cuda}" \
  --out results/leakage_d_json
python3 analyze_unified_phosphorus_benchmark.py \
  --input results/leakage_d_json \
  --output results/leakage_d_paper

# Decomposition with row and partition guards
python3 analyze_leakage_dose.py

echo "Leakage dose done. Decomposition in results/leakage_dose_paper"

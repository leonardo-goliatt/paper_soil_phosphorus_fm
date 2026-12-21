#!/usr/bin/env bash
# Leakage dose arm, design in docs/leakage_dose.md.
# Arm A (core, grouped by reference) reuses the primary JSONs.
# This script runs arms B, C and D, 10 repetitions each.
set -euo pipefail
cd "$(dirname "$0")"

python3 prepare_data.py
python3 check_data.py

# Arm B: core features, random split
python3 run_unified_phosphorus_benchmark.py \
  --feature-sets core \
  --split random \
  --runs 10 --trials 30 --inner-folds 5 \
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
  --runs 10 --trials 30 --inner-folds 5 \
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
  --runs 10 --trials 30 --inner-folds 5 \
  --models dummy elasticnet knn svr xgb tabicl \
  --device "${DEVICE:-cuda}" \
  --out results/leakage_d_json
python3 analyze_unified_phosphorus_benchmark.py \
  --input results/leakage_d_json \
  --output results/leakage_d_paper

echo "Leakage dose done. Summaries in results/leakage_b_paper, results/leakage_c_paper, results/leakage_d_paper"

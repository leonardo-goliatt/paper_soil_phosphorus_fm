#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

# 1. Canonical data and audit
python3 prepare_data.py
python3 check_data.py

# 2. Primary arm: grouped by source publication, 20 repetitions
python3 run_unified_phosphorus_benchmark.py \
  --feature-sets core core_clay core_tn_clay \
  --split reference \
  --runs 20 --trials 30 --inner-folds 5 \
  --models dummy elasticnet knn svr xgb tabicl \
  --device "${DEVICE:-cuda}" \
  --out results/reference_json
python3 analyze_unified_phosphorus_benchmark.py \
  --input results/reference_json \
  --output results/reference_paper

# 3. Secondary arm: grouped by site
python3 run_unified_phosphorus_benchmark.py \
  --feature-sets core \
  --split site \
  --runs 20 --trials 30 --inner-folds 5 \
  --models dummy elasticnet knn svr xgb tabicl \
  --device "${DEVICE:-cuda}" \
  --out results/site_json
python3 analyze_unified_phosphorus_benchmark.py \
  --input results/site_json \
  --output results/site_paper

# 4. Transfer arm: leave-one-country-out
python3 run_unified_phosphorus_benchmark.py \
  --feature-sets core \
  --split loco \
  --trials 30 --inner-folds 5 \
  --models dummy elasticnet knn svr xgb tabicl \
  --device "${DEVICE:-cuda}" \
  --out results/loco_json
python3 analyze_unified_phosphorus_benchmark.py \
  --input results/loco_json \
  --output results/loco_paper

echo "Complete. Summaries in results/reference_paper, results/site_paper, results/loco_paper"

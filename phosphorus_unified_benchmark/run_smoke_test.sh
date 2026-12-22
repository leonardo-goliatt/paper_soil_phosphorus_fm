#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 prepare_data.py
python3 check_data.py
python3 run_unified_phosphorus_benchmark.py \
  --feature-sets core \
  --targets labile_pi occluded_p \
  --split reference \
  --runs 1 --trials 2 --inner-folds 3 \
  --models dummy elasticnet knn svr xgb rf extratrees tabicl \
  --device "${DEVICE:-cuda}" \
  --out results/smoke_json
python3 analyze_unified_phosphorus_benchmark.py \
  --input results/smoke_json \
  --output results/smoke_paper
echo "Smoke test done. Inspect results/smoke_paper/summary.md"

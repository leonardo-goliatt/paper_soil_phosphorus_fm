#!/usr/bin/env bash
# Paired replication on the He et al. (2023) training table.
# Usage: bash run_he2023.sh [he_design|dose|all]
#   he_design  their design: 11 predictors with total P, random split,
#              RF against TabICL and controls, 5 repetitions
#   dose       2x2 leakage dose on the same 1,263 rows: total P in/out
#              crossed with random/grouped-by-reference split
set -euo pipefail
cd "$(dirname "$0")"
STAGE="${1:-all}"
MODELS="dummy elasticnet knn svr xgb rf extratrees tabicl"

python3 prepare_he2023.py

run_arm () {
  local feature_set="$1" split="$2" out="$3"
  python3 run_unified_phosphorus_benchmark.py \
    --feature-sets "$feature_set" --split "$split" \
    --runs 5 --trials 30 --inner-folds 5 \
    --models $MODELS --device cuda --out "results/$out"
  python3 analyze_unified_phosphorus_benchmark.py \
    --input "results/$out" --output "results/${out%_json}_paper"
}

if [ "$STAGE" = "he_design" ] || [ "$STAGE" = "all" ]; then
  run_arm he2023_11 random he2023_d_json
fi
if [ "$STAGE" = "dose" ] || [ "$STAGE" = "all" ]; then
  run_arm he2023_10_nototalp reference he2023_a_json
  run_arm he2023_10_nototalp random    he2023_b_json
  run_arm he2023_11           reference he2023_c_json
  # Arm D already ran in he_design; resume skips finished JSONs.
  run_arm he2023_11           random    he2023_d_json
  python3 analyze_leakage_dose.py --preset he2023
fi
echo "He2023 stage $STAGE done."

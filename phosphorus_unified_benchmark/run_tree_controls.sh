#!/usr/bin/env bash
# RandomForest and ExtraTrees controls, added 2026-12-21 after the
# leakage dose closed. Random forest is the classical benchmark of
# the Hedley literature (He et al. 2023), so the control set needs it.
#
# Same protocol as every other classical model: Optuna TPE, 30 trials,
# 5 inner folds grouped like the outer split, log1p target, identical
# outer partitions. Only the two new models run here, into the same
# result directories, so the JSONs already on disk stay untouched and
# the analyzers pick the new models up with no change.
#
# Guard: do not rerun the full model list into an existing directory.
# The runner changed, its code hash sits in every JSON config, and the
# resume check rejects old JSONs as incompatible. New arms in fresh
# directories can take the full list.
#
# Usage: bash run_tree_controls.sh [dose|reference|all]
#   dose       arms A to D, 5 runs, 240 fits, headline table first
#   reference  primary core arm, 20 runs, 240 fits
#   all        both, in that order
set -euo pipefail
cd "$(dirname "$0")"
STAGE="${1:-dose}"

run_arm() {
  # feature_set split runs out_dir paper_dir
  python3 run_unified_phosphorus_benchmark.py \
    --feature-sets "$1" \
    --split "$2" \
    --runs "$3" --trials 30 --inner-folds 5 \
    --models rf extratrees \
    --device cpu \
    --out "$4"
  python3 analyze_unified_phosphorus_benchmark.py \
    --input "$4" \
    --output "$5"
}

if [ "$STAGE" = "dose" ] || [ "$STAGE" = "all" ]; then
  run_arm core_common reference 5 results/leakage_a_json results/leakage_a_paper
  run_arm core_common random    5 results/leakage_b_json results/leakage_b_paper
  run_arm core_totalp reference 5 results/leakage_c_json results/leakage_c_paper
  run_arm core_totalp random    5 results/leakage_d_json results/leakage_d_paper
  python3 analyze_leakage_dose.py
  echo "Tree controls in dose arms done. Decomposition in results/leakage_dose_paper"
fi

if [ "$STAGE" = "reference" ] || [ "$STAGE" = "all" ]; then
  run_arm core reference 20 results/reference_json results/reference_paper
  echo "Tree controls in primary core arm done. Summary in results/reference_paper"
fi

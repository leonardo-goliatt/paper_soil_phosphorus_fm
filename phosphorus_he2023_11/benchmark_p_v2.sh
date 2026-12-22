#!/usr/bin/env bash
# Experimento completo: 3 splits x com/sem total P x RF, TabICL, TabPFN.
# Pula o que ja existe em results_rf_tabicl (per_fold do cenario e modelo).
set -u
cd "$(dirname "$0")"
REPEATS=${REPEATS:-25}
OUT=results_rf_tabicl  
mkdir -p "$OUT"

declare -A NAME=( [tabpfn]=TabPFN [rf]=RF_R [tabicl]=TabICL )

run_one() {  # split pset_flag pset_tag model python
  local split=$1 flag=$2 pset=$3 model=$4 py=$5
  local tag="${split}__${pset}__${NAME[$model]}"
  if [ -f "$OUT/per_fold_${tag}.csv" ]; then
    echo "SKIP $tag (ja existe)"
    return
  fi
  echo "RUN  $tag"
  # shellcheck disable=SC2086
  "$py" benchmark_p_v2.py --split "$split" $flag --models "$model" \
        --device cuda --repeats "$REPEATS" --out "$OUT" \
    || echo "FALHOU $tag, seguindo"
}

for split in random reference country; do
  for pset in com_p sem_p; do
    flag=""; [ "$pset" = sem_p ] && flag="--no-total-p"
    run_one "$split" "$flag" "$pset" rf python3
    run_one "$split" "$flag" "$pset" tabicl python3
    if [ -x .venv-tabpfn/bin/python ]; then
      run_one "$split" "$flag" "$pset" tabpfn .venv-tabpfn/bin/python
    else
      echo "SKIP ${split}__${pset}__TabPFN (sem .venv-tabpfn)"
    fi
  done
done

python3 analise_p_v2.py --input "$OUT"

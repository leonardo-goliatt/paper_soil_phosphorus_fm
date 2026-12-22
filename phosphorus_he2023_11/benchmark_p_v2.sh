
REPEATS=5

# reference com total P, refazer o que sumiu do repo
python3 benchmark_p_v2.py --split reference --models rf tabicl --device cuda --repeats $REPEATS
# sem total P nos três splits
python3 benchmark_p_v2.py --split random --no-total-p --models rf tabicl --device cuda --repeats $REPEATS
python3 benchmark_p_v2.py --split reference --no-total-p --models rf tabicl --device cuda --repeats $REPEATS
python3 benchmark_p_v2.py --split country --no-total-p --models rf tabicl --device cuda --repeats $REPEATS

# TabPFN nos seis cenários, no venv dele
#for s in random reference country; do
#  .venv-tabpfn/bin/python benchmark_p_v2.py --split $s --models tabpfn --device cuda --repeats $REPEATS
#  .venv-tabpfn/bin/python benchmark_p_v2.py --split $s --no-total-p --models tabpfn --device cuda --repeats $REPEATS
#done

# analise
python3 analise_p_v2.py --input results_rf_tabicl
# paper_soil_phosphorus_fm

Tabular foundation models for soil phosphorus Hedley fractions under
leakage-safe grouped validation. Same process, protocol and idea as the
soil-hydraulic pedotransfer paper, data swapped to phosphorus.

Question: can a tabular foundation model predict Hedley phosphorus
fractions from cheap soil and climate descriptors, when validation
groups by source publication, site and country?

Data: PANGAEA 10.1594/PANGAEA.883611, Hou et al. (2018), Scientific
Data 5, 180166. 802 samples, 98 references, 180 named sites, 36
countries. Six primary targets mirror the Hedley pools of He et al.
(2023): labile Pi, labile Po, moderately labile Pi, moderately labile
Po, primary mineral P, occluded P.

Everything runnable lives in `phosphorus_unified_benchmark/`:

```bash
cd phosphorus_unified_benchmark
bash run_smoke_test.sh     # audit plus one split, two targets, all models
bash run_complete.sh       # official arms: reference, site, leave-one-country-out
```

Set `DEVICE=cpu` when CUDA is unavailable. Read
`phosphorus_unified_benchmark/docs/audit.md` before the official run:
two derived columns encode missing values as zero and are rejected,
complete-case denominators are declared per target, and total P stays
out of the predictors in the primary arm.

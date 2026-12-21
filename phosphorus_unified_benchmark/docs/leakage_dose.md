# Leakage dose arm, predeclared 2026-12-21

Purpose: measure how many R2 points the permissive design buys, so the
gap between literature numbers near 0.6 and this paper's grouped
numbers becomes a measured quantity with a figure, instead of a
discussion paragraph.

## Design, 2 by 2

| Arm | Features | Split | Role |
|---|---|---|---|
| A | core_common | grouped by reference | control |
| B | core_common | random rows | dose: split leakage |
| C | core + total_p | grouped by reference | dose: target leakage |
| D | core + total_p | random rows | dose: both, literature-like |

total_p is the sum of the Hedley fractions, the leading predictor in
He et al. (2023). Arms C and D exist to quantify inflation. No claim
about deployable prediction may cite them.

## Common rows, corrected 2026-12-21 after a partial arm B

The first version of this design reused the primary arm JSONs as arm
A. That comparison was flawed: core holds 484 rows and core_totalp
holds 479, because total_p is missing on 5 core rows, 4 of them from
Selmants and Hart 2010. For labile_pi the reference count falls from
60 to 58, so same-seed grouped partitions draw different studies and
the C minus A component would mix target leakage with a change of
rows and partitions.

Arm B had already run partially on core rows when this was caught,
TabICL labile_pi mean 0.596 over 10 runs. Those JSONs stay as a
legacy check and leave the decomposition. Correction: core_common carries
the core features on exactly the 479 rows where total_p is measured.
All four arms share one row universe per target. Arms A and C share
identical grouped test codes run by run, arms B and D share identical
random test codes run by run. analyze_leakage_dose.py verifies both
guards and stops if either fails. Arm A is therefore rerun inside
run_leakage_dose.sh instead of reusing the primary JSONs. The primary
arm stays the headline result on its full 484 rows, this arm is a
paired decomposition on the common subset.

Inner HPO folds stay grouped by reference in all four arms, including
the random outer arms. The dose therefore isolates the outer split
and the target predictor, holding tuning discipline fixed. A fully
permissive pipeline would also tune on random folds and could inflate
further, so the split component measured here is a lower bound on
that broader practice.

## Settings

Six primary targets, six models, 30 HPO trials, 5 inner folds, log1p
target, identical to the primary arm. Five repetitions per arm, seeds
matching the first five primary repetitions. Amendment by Leo on
2026-12-21, after the partial legacy arm B: the split dose in
labile_pi is near half an R2 point with run-to-run sd near 0.07, so
five repetitions pin each arm mean to a standard error near 0.03,
small against the effect being decomposed. The primary arm keeps its
20 repetitions untouched.

## Reading rule, declared before running

Dose effect per target and model: mean log1p R2 of arm D minus arm A,
with B minus A and C minus A as the split and target components, and
the interaction (D minus C) minus (B minus A). Report all six targets
and all six models, no selection. If arm D lands near 0.6 while arm
A stays near 0.3, the manuscript states that the literature number is
reproduced only under target leakage plus random splitting, with the
measured decomposition. If arm D also stays low, the manuscript
states that cheap descriptors carry weak signal for Hedley pools in
this compilation under every design tested.

## Run, after the core reference stage finishes

```bash
cd phosphorus_unified_benchmark
bash run_leakage_dose.sh
```

Outputs: results/leakage_{a,b,c,d}_json, per-arm summaries in
results/leakage_{a,b,c,d}_paper, decomposition in
results/leakage_dose_paper. Estimated cost at the measured pace: 120
tasks, near 2 hours, XGBoost dominant. Interrupted runs resume by
JSON.

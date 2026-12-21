#!/usr/bin/env python3
"""Decompose the leakage dose, design in docs/leakage_dose.md.

Reads the four arm directories (A core_common grouped, B core_common
random, C core_totalp grouped, D core_totalp random) and writes:
- dose_by_target_model.csv  mean log1p R2 per arm and the paired
                            components B-A, C-A, D-A and the interaction
                            (D-C)-(B-A), bootstrap intervals over runs
- dose_summary.md           headline table, all targets and models

Guards, checked before any number is reported: every arm holds the
same row universe per target, arms A and C share identical test codes
run by run, and arms B and D share identical test codes run by run.
A failed guard stops the analysis, because the decomposition would
mix the dose with a change of rows or partitions.

Repeated partitions share rows, so intervals are descriptive. The
effect size carries the claim, as declared in the protocol.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ARMS = {
    "A": ("results/leakage_a_json", "core_common", "reference"),
    "B": ("results/leakage_b_json", "core_common", "random"),
    "C": ("results/leakage_c_json", "core_totalp", "reference"),
    "D": ("results/leakage_d_json", "core_totalp", "random"),
}
COMPONENTS = {
    "split_dose_B_minus_A": ("B", "A"),
    "target_dose_C_minus_A": ("C", "A"),
    "total_dose_D_minus_A": ("D", "A"),
}


def load_arm(arm: str, directory: Path) -> pd.DataFrame:
    # Only this arm's feature set, so legacy JSONs from the first
    # core-rows version of arm B can stay in the directory untouched.
    feature_set = ARMS[arm][1]
    rows = []
    for path in sorted(directory.glob(f"{feature_set}__*.json")):
        rec = json.loads(path.read_text())
        rows.append({
            "arm": arm,
            "feature_set": rec["feature_set"],
            "target": rec["target"],
            "split": rec["config"]["split"],
            "run": rec["run"],
            "model": rec["model"],
            "r2_log1p": rec["metrics_log1p"]["r2"],
            "train_codes": tuple(sorted(rec["split"]["train_codes"])),
            "test_codes": tuple(sorted(rec["split"]["test_codes"])),
        })
    if not rows:
        raise SystemExit(f"Arm {arm}: no JSON records in {directory}")
    return pd.DataFrame(rows)


def check_guards(df: pd.DataFrame) -> None:
    for arm, (_, feature_set, split) in ARMS.items():
        sub = df[df.arm == arm]
        bad = sub[(sub.feature_set != feature_set) | (sub.split != split)]
        if len(bad):
            raise SystemExit(
                f"Arm {arm}: expected {feature_set}/{split}, found "
                f"{sorted(set(zip(bad.feature_set, bad.split)))}")
    keys = ["target", "model", "run"]
    piv = {arm: df[df.arm == arm].set_index(keys)
           for arm in ARMS}
    base = set(piv["A"].index)
    for arm in "BCD":
        if set(piv[arm].index) != base:
            raise SystemExit(
                f"Arm {arm} keys differ from arm A: "
                f"{len(base)} against {len(piv[arm])} records")
    for key in sorted(base):
        universe = {arm: set(piv[arm].loc[key, "train_codes"])
                    | set(piv[arm].loc[key, "test_codes"]) for arm in ARMS}
        if len({frozenset(u) for u in universe.values()}) != 1:
            raise SystemExit(f"Row universe differs across arms at {key}")
        if piv["A"].loc[key, "test_codes"] != piv["C"].loc[key, "test_codes"]:
            raise SystemExit(f"A and C test codes differ at {key}")
        if piv["B"].loc[key, "test_codes"] != piv["D"].loc[key, "test_codes"]:
            raise SystemExit(f"B and D test codes differ at {key}")


def boot_ci(delta: np.ndarray, rng: np.random.Generator,
            n_boot: int = 10000) -> tuple[float, float]:
    if len(delta) == 1:
        return float(delta[0]), float(delta[0])
    boots = rng.choice(delta, size=(n_boot, len(delta)),
                       replace=True).mean(axis=1)
    return float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    for arm, (default, _, _) in ARMS.items():
        ap.add_argument(f"--arm-{arm.lower()}", default=default)
    ap.add_argument("--output", default="results/leakage_dose_paper")
    args = ap.parse_args()

    frames = [load_arm(arm, Path(getattr(args, f"arm_{arm.lower()}")))
              for arm in ARMS]
    df = pd.concat(frames, ignore_index=True)
    check_guards(df)

    rng = np.random.default_rng(20261221)
    rows = []
    for (target, model), grp in df.groupby(["target", "model"]):
        wide = grp.pivot(index="run", columns="arm", values="r2_log1p")
        row = {"target": target, "model": model, "n_runs": len(wide)}
        for arm in ARMS:
            row[f"r2_log1p_{arm}"] = float(wide[arm].mean())
        for name, (hi, lo) in COMPONENTS.items():
            delta = (wide[hi] - wide[lo]).to_numpy()
            row[name] = float(delta.mean())
            row[f"{name}_ci95_low"], row[f"{name}_ci95_high"] = \
                boot_ci(delta, rng)
        interaction = ((wide["D"] - wide["C"])
                       - (wide["B"] - wide["A"])).to_numpy()
        row["interaction"] = float(interaction.mean())
        row["interaction_ci95_low"], row["interaction_ci95_high"] = \
            boot_ci(interaction, rng)
        rows.append(row)
    out_df = pd.DataFrame(rows).sort_values(["target", "model"])

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(out / "dose_by_target_model.csv", index=False)

    cols = ["target", "model", "n_runs", "r2_log1p_A", "r2_log1p_B",
            "r2_log1p_C", "r2_log1p_D", "split_dose_B_minus_A",
            "target_dose_C_minus_A", "total_dose_D_minus_A", "interaction"]
    lines = [
        "# Leakage dose decomposition",
        "",
        "Metric: R2 on log1p target, mean over runs. A core grouped by "
        "reference, B core random, C core plus total P grouped, "
        "D core plus total P random. All arms share one row universe "
        "per target; A and C share test codes run by run, B and D "
        "share test codes run by run. Guards verified in code.",
        "",
        out_df[cols].round(3).to_markdown(index=False),
        "",
        "Reading rule declared in docs/leakage_dose.md before running. "
        "Intervals over runs are in dose_by_target_model.csv and are "
        "descriptive, partitions share rows.",
    ]
    (out / "dose_summary.md").write_text("\n".join(lines) + "\n")
    print(f"Dose analysis written to {out} "
          f"({len(df)} fits, guards passed)")


if __name__ == "__main__":
    main()

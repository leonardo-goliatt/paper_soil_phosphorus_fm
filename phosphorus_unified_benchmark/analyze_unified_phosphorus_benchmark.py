#!/usr/bin/env python3
"""Paired analysis of the phosphorus benchmark JSON records.

Reads results/json/*.json, writes to the output directory:
- per_fit.csv           one row per fit, metrics and timings flattened
- summary_by_task.csv   mean and sd of log1p R2 per task and model
- paired_deltas.csv     TabICL minus each baseline, paired by identical
                        split hash, with bootstrap interval, Wilcoxon
                        p-value and Holm correction across the family
- pareto_cost.csv       median total seconds against mean log1p R2
- summary.md            headline table for the manuscript draft

Repeated partitions share rows, so p-values are descriptive. The effect
size with its interval carries the claim, as declared in the protocol.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


def load_records(input_dir: Path) -> pd.DataFrame:
    rows = []
    for path in sorted(input_dir.glob("*.json")):
        rec = json.loads(path.read_text())
        rows.append({
            "file": path.name,
            "feature_set": rec["feature_set"],
            "target": rec["target"],
            "split": rec["config"]["split"],
            "split_hash": rec["split"]["hash"],
            "run": rec["run"],
            "model": rec["model"],
            "n_train": rec["split"]["n_train"],
            "n_test": rec["split"]["n_test"],
            "r2": rec["metrics"]["r2"],
            "r2_log1p": rec["metrics_log1p"]["r2"],
            "rmse": rec["metrics"]["rmse"],
            "mae": rec["metrics"]["mae"],
            "ccc_log1p": rec["metrics_log1p"]["ccc"],
            "total_seconds": rec["timing"]["total_seconds"],
            "hpo_seconds": (rec["hpo"] or {}).get("seconds", 0.0),
        })
    if not rows:
        raise SystemExit(f"No JSON records in {input_dir}")
    return pd.DataFrame(rows)


def holm(pvalues: pd.Series) -> pd.Series:
    order = pvalues.sort_values()
    m = len(order)
    adjusted = {}
    running = 0.0
    for rank, (idx, p) in enumerate(order.items()):
        running = max(running, (m - rank) * p)
        adjusted[idx] = min(running, 1.0)
    return pd.Series(adjusted).reindex(pvalues.index)


def paired_deltas(df: pd.DataFrame, reference: str = "tabicl",
                  n_boot: int = 10000, seed: int = 20261221) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    keys = ["feature_set", "target", "split", "split_hash"]
    ref = df[df.model == reference].set_index(keys)["r2_log1p"]
    for model in sorted(set(df.model) - {reference}):
        other = df[df.model == model].set_index(keys)["r2_log1p"]
        joined = pd.concat([ref.rename("ref"), other.rename("other")],
                           axis=1, join="inner").dropna()
        for (feature_set, target, split), grp in joined.groupby(
                level=[0, 1, 2]):
            delta = (grp["ref"] - grp["other"]).to_numpy()
            if len(delta) == 0:
                continue
            boots = rng.choice(delta, size=(n_boot, len(delta)),
                               replace=True).mean(axis=1)
            if len(delta) >= 6 and np.any(delta != 0):
                p_value = float(stats.wilcoxon(delta).pvalue)
            else:
                p_value = float("nan")
            rows.append({
                "feature_set": feature_set, "target": target,
                "split": split, "baseline": model,
                "n_pairs": int(len(delta)),
                "mean_delta_r2_log1p": float(delta.mean()),
                "median_delta_r2_log1p": float(np.median(delta)),
                "ci95_low": float(np.percentile(boots, 2.5)),
                "ci95_high": float(np.percentile(boots, 97.5)),
                "wins": int((delta > 0).sum()),
                "wilcoxon_p": p_value,
            })
    out = pd.DataFrame(rows)
    if len(out) and out["wilcoxon_p"].notna().any():
        mask = out["wilcoxon_p"].notna()
        out.loc[mask, "wilcoxon_p_holm"] = holm(out.loc[mask, "wilcoxon_p"])
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", default="results/json")
    ap.add_argument("--output", default="results/paper")
    args = ap.parse_args()
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    df = load_records(Path(args.input))
    df.to_csv(out / "per_fit.csv", index=False)

    summary = (df.groupby(["feature_set", "target", "split", "model"])
                 .agg(n_fits=("r2_log1p", "size"),
                      r2_log1p_mean=("r2_log1p", "mean"),
                      r2_log1p_sd=("r2_log1p", "std"),
                      r2_mean=("r2", "mean"),
                      mae_mean=("mae", "mean"),
                      seconds_median=("total_seconds", "median"))
                 .reset_index())
    summary.to_csv(out / "summary_by_task.csv", index=False)

    deltas = paired_deltas(df)
    deltas.to_csv(out / "paired_deltas.csv", index=False)

    # One Pareto row per arm: never average across feature sets or
    # split schemes, random and grouped arms are different questions.
    pareto = (summary.groupby(["feature_set", "split", "model"])
                     .agg(tasks=("target", "size"),
                          r2_log1p_macro=("r2_log1p_mean", "mean"),
                          seconds_median=("seconds_median", "median"))
                     .reset_index())
    pareto.to_csv(out / "pareto_cost.csv", index=False)

    lines = ["# Phosphorus benchmark summary", "",
             f"Fits: {len(df)}. Metric: R2 on log1p target, mean over runs.",
             ""]
    pivot = summary.pivot_table(
        index=["feature_set", "target", "split"], columns="model",
        values="r2_log1p_mean")
    lines.append(pivot.round(3).to_markdown())
    lines += ["", "## Paired deltas, TabICL minus baseline", ""]
    if len(deltas):
        lines.append(deltas.round(3).to_markdown(index=False))
    else:
        lines.append("No TabICL records yet.")
    (out / "summary.md").write_text("\n".join(lines) + "\n")
    print(f"Analysis written to {out} ({len(df)} fits)")


if __name__ == "__main__":
    main()

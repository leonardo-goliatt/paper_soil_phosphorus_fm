#!/usr/bin/env python3
"""Duplicate, grouping and missingness audit for the phosphorus tables.

Run before any benchmark. Writes results/audit/audit.json and
results/audit/target_denominators.csv, prints the headline numbers.

Checks, mirroring the pedotransfer audit:
- exact duplicate rows in the raw file, Code excluded;
- repeated predictor vectors per feature set, excess rows, multiplicity,
  and the share of a random 70/30 test set expected to hold an identical
  twin in training;
- label conflicts inside repeated predictor vectors, per target;
- missing-as-zero encoding in the derived aggregate columns;
- grouping structure: references, site groups, countries, rows per group,
  site names spanning several references;
- denominators per target and feature set;
- coordinate and texture sanity flags.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from data_loader import SPECS, TARGETS, load_feature_set

DERIVED_ZERO_TRAPS = [("P inorg_8", "P"), ("P inorg_9", "P inorg_4")]


def repeated_vector_stats(df: pd.DataFrame, features: list[str]) -> dict:
    keys = pd.util.hash_pandas_object(df[features], index=False)
    counts = keys.value_counts()
    repeated = counts[counts > 1]
    n = len(df)
    # Expected share of test rows with an identical twin in training
    # under a random 70/30 split, summed over duplicate groups.
    twin_share = float(sum(
        c * (1 - 0.30 ** (c - 1)) for c in repeated
    ) / n) if n else 0.0
    return {
        "n_rows": int(n),
        "n_unique_vectors": int(counts.size),
        "excess_rows": int(n - counts.size),
        "rows_in_repeated_groups": int(repeated.sum()),
        "max_multiplicity": int(counts.max()) if n else 0,
        "expected_test_twin_share_random_split": round(twin_share, 4),
    }


def label_conflicts(df: pd.DataFrame, features: list[str]) -> dict:
    keys = pd.util.hash_pandas_object(df[features], index=False)
    out = {}
    for target in TARGETS:
        sub = df.assign(_k=keys).dropna(subset=[target])
        grouped = sub.groupby("_k")[target]
        sizes = grouped.size()
        multi = sizes[sizes > 1].index
        if len(multi) == 0:
            out[target] = {"repeated_groups": 0, "groups_with_label_spread": 0,
                           "max_label_range": 0.0}
            continue
        ranges = grouped.max().loc[multi] - grouped.min().loc[multi]
        out[target] = {
            "repeated_groups": int(len(multi)),
            "groups_with_label_spread": int((ranges > 0).sum()),
            "max_label_range": float(ranges.max()),
        }
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw", default="data/raw/phosphorus_883611.csv")
    ap.add_argument("--processed-dir", default="data/processed")
    ap.add_argument("--out", default="results/audit")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    raw = pd.read_csv(args.raw)
    audit: dict = {"raw_rows": int(len(raw)),
                   "raw_columns": int(raw.shape[1])}
    audit["exact_duplicate_rows_excl_code"] = int(
        raw.duplicated(subset=[c for c in raw.columns if c != "Code"]).sum())

    audit["missing_as_zero_traps"] = {}
    for derived, source in DERIVED_ZERO_TRAPS:
        audit["missing_as_zero_traps"][derived] = {
            "source_column": source,
            "derived_zeros": int((raw[derived] == 0).sum()),
            "source_missing": int(raw[source].isna().sum()),
            "derived_zero_and_source_missing": int(
                ((raw[derived] == 0) & raw[source].isna()).sum()),
        }

    audit["grouping_raw"] = {
        "references": int(raw["Reference"].nunique()),
        "named_sites": int(raw["Site"].nunique()),
        "rows_missing_site": int(raw["Site"].isna().sum()),
        "countries": int(raw["Country"].nunique()),
        "rows_missing_country": int(raw["Country"].isna().sum()),
        "rows_per_reference_max": int(raw.groupby("Reference").size().max()),
        "site_names_spanning_multiple_references": int(
            (raw.dropna(subset=["Site"])
                .groupby("Site")["Reference"].nunique() > 1).sum()),
        "unique_coordinate_pairs": int(
            raw.dropna(subset=["Latitude 2", "Longitude 2"])
               .drop_duplicates(subset=["Latitude 2", "Longitude 2"]).shape[0]),
    }

    texture = raw[["Sand", "Silt", "<2 µm"]].sum(axis=1, min_count=3)
    audit["texture_sanity"] = {
        "complete_rows": int(texture.notna().sum()),
        "sum_median": float(texture.median()),
        "rows_sum_within_98_102": int(texture.between(98, 102).sum()),
        "sum_min": float(texture.min()),
        "sum_max": float(texture.max()),
    }
    audit["coord_suspect_rows"] = int(
        ((raw["Country"] == "Germany") & (raw["Latitude 2"] > 60)).sum())

    audit["feature_sets"] = {}
    denom_rows = []
    for name in SPECS:
        data = load_feature_set(name, args.processed_dir)
        df, features = data["frame"], data["feature_names"]
        stats = repeated_vector_stats(df, features)
        stats["label_conflicts"] = label_conflicts(df, features)
        stats["references"] = int(df["reference"].nunique())
        stats["site_groups"] = int(df["site_group"].nunique())
        stats["countries"] = int(df["country"].nunique())
        audit["feature_sets"][name] = stats
        for target in TARGETS:
            sub = df.dropna(subset=[target])
            denom_rows.append({
                "feature_set": name, "target": target,
                "n": int(len(sub)), "zeros": int((sub[target] == 0).sum()),
                "references": int(sub["reference"].nunique()),
                "site_groups": int(sub["site_group"].nunique()),
                "countries": int(sub["country"].nunique()),
                "median_mg_kg": float(sub[target].median()),
                "max_mg_kg": float(sub[target].max()),
            })
        print(f"{name:14s} rows={stats['n_rows']:4d} "
              f"unique_X={stats['n_unique_vectors']:4d} "
              f"excess={stats['excess_rows']:3d} "
              f"twin_share={stats['expected_test_twin_share_random_split']:.3f}")

    print(f"raw exact duplicate rows (Code excluded): "
          f"{audit['exact_duplicate_rows_excl_code']}")
    for derived, trap in audit["missing_as_zero_traps"].items():
        print(f"missing-as-zero trap {derived}: "
              f"{trap['derived_zero_and_source_missing']} zeros are missing "
              f"values of {trap['source_column']}")
    print(f"grouping: {audit['grouping_raw']}")

    (out / "audit.json").write_text(json.dumps(audit, indent=2))
    pd.DataFrame(denom_rows).to_csv(out / "target_denominators.csv",
                                    index=False)
    print(f"Audit written to {out}")


if __name__ == "__main__":
    main()

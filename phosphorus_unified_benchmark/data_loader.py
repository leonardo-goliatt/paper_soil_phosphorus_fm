#!/usr/bin/env python3
"""Canonical loader for the processed soil-phosphorus tables.

Reads ONLY data/processed/phosphorus_<feature_set>.csv, produced by
prepare_data.py. Rows are complete on the feature set. Targets may carry
missing values; load_task filters to one target and reports the exact
denominator, so no task ever trains on a silently imputed outcome.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

TARGETS = (
    "labile_pi", "labile_po", "moderately_labile_pi",
    "moderately_labile_po", "primary_mineral_p", "occluded_p",
    "total_p", "organic_p_agg",
)
# The six Hedley pools of He et al. (2023), primary claim surface.
PRIMARY_TARGETS = TARGETS[:6]

CORE = ("ph", "toc_pct", "mat_c", "map_mm", "aridity_index",
        "elevation_m", "depth_cm")


@dataclass(frozen=True)
class FeatureSetSpec:
    name: str
    filename: str
    features: tuple[str, ...]


SPECS = {
    "core": FeatureSetSpec("core", "phosphorus_core.csv", CORE),
    "core_clay": FeatureSetSpec(
        "core_clay", "phosphorus_core_clay.csv", CORE + ("clay_pct",)),
    "core_tn_clay": FeatureSetSpec(
        "core_tn_clay", "phosphorus_core_tn_clay.csv",
        ("ph", "toc_pct", "tn_pct", "mat_c", "map_mm", "aridity_index",
         "elevation_m", "depth_cm", "clay_pct")),
    # Leakage-dose arm only, see docs/leakage_dose.md.
    "core_totalp": FeatureSetSpec(
        "core_totalp", "phosphorus_core_totalp.csv", CORE + ("total_p",)),
    # Leakage-dose control: core features, core_totalp rows.
    "core_common": FeatureSetSpec(
        "core_common", "phosphorus_core_common.csv", CORE),
    # He et al. (2023) paired replication, see prepare_he2023.py.
    # Same 1,263 complete rows in both; total P in or out.
    "he2023_11": FeatureSetSpec(
        "he2023_11", "phosphorus_he2023_11.csv",
        ("depth_cm", "mat_c", "map_mm", "elevation_m", "clay_g_kg",
         "sand_g_kg", "ph", "soc_g_kg", "weathering_stage",
         "biome_boreal_forest", "biome_desert", "biome_grassland",
         "biome_savanna", "biome_temperate_forest",
         "biome_tropical_forest", "biome_tundra", "total_p")),
    "he2023_10_nototalp": FeatureSetSpec(
        "he2023_10_nototalp", "phosphorus_he2023_10_nototalp.csv",
        ("depth_cm", "mat_c", "map_mm", "elevation_m", "clay_g_kg",
         "sand_g_kg", "ph", "soc_g_kg", "weathering_stage",
         "biome_boreal_forest", "biome_desert", "biome_grassland",
         "biome_savanna", "biome_temperate_forest",
         "biome_tropical_forest", "biome_tundra")),
}

GROUP_COLUMNS = {
    "reference": "reference",
    "site": "site_group",
    "country": "country",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_feature_set(name: str,
                     processed_dir: str | Path = "data/processed") -> dict:
    key = name.lower()
    if key not in SPECS:
        raise KeyError(f"Unknown feature set {name!r}. "
                       f"Choices: {', '.join(SPECS)}")
    spec = SPECS[key]
    path = Path(processed_dir) / spec.filename
    if not path.exists():
        raise FileNotFoundError(
            f"Processed table not found: {path}. Run prepare_data.py first.")
    df = pd.read_csv(path)
    expected = list(spec.features) + list(TARGETS)
    missing = [c for c in expected if c not in df.columns]
    if missing:
        raise ValueError(f"{key}: missing expected columns: {missing}")
    if df[list(spec.features)].isna().any().any():
        bad = df[list(spec.features)].isna().sum()
        raise ValueError(f"{key}: NaNs in feature columns:\n{bad[bad > 0]}")
    return {
        "name": spec.name,
        "path": str(path.resolve()),
        "file_sha256": sha256_file(path),
        "feature_names": list(spec.features),
        "target_names": list(TARGETS),
        "frame": df,
    }


def load_task(feature_set: str, target: str,
              processed_dir: str | Path = "data/processed") -> dict:
    """One single-output task: rows complete on features and target."""
    if target not in TARGETS:
        raise KeyError(f"Unknown target {target!r}. Choices: {', '.join(TARGETS)}")
    data = load_feature_set(feature_set, processed_dir)
    df = data["frame"].dropna(subset=[target]).reset_index(drop=True)
    data.update({
        "target": target,
        "frame": df,
        "X": df[data["feature_names"]].to_numpy(dtype=np.float64),
        "y": df[target].to_numpy(dtype=np.float64),
        "codes": df["code"].to_numpy(dtype=int),
        "groups": {label: df[col].astype(str).to_numpy()
                   for label, col in GROUP_COLUMNS.items()},
        "n_rows": len(df),
    })
    return data

#!/usr/bin/env python3
"""Build canonical processed tables from the raw PANGAEA 883611 download.

Source: Hou, E. (2017), Soil phosphorus fractions in global natural
terrestrial ecosystems, PANGAEA, doi:10.1594/PANGAEA.883611.
Descriptor paper: Hou et al. (2018), Scientific Data 5, 180166,
doi:10.1038/sdata.2018.166.

Column mapping was read from the PANGAEA parameter table, where repeated
short names (P, P inorg, P org) are disambiguated only by the Comment
field. The flattened CSV suffixes (_2, _3, ...) follow parameter order.

Corrections applied here, each recorded in data/processed/manifest.json:
1. primary_mineral_p and moderately_labile_pi come from the source
   fraction columns (HCl Pi, OH Pi), never from the derived aggregate
   columns P inorg_8 / P inorg_9, which encode missing values as zero
   (93 and 51 rows respectively).
2. Country is filled with "Jamaica" for the two rows whose Site is
   Jamaica and whose Country is missing (flagged in country_filled).
3. The seven Droe (Germany) rows at latitude 63.23 are flagged in
   coord_suspect and kept, values unchanged.
4. Depth soil is renamed depth_cm: PANGAEA declares metres, the values
   (median 10, max 450) are centimetres.

Outputs one CSV per feature set. Rows are complete on the feature set;
targets keep their missing values and the runner filters per target, so
every task denominator stays explicit.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

# Raw column -> canonical name. Targets first, then predictors, then groups.
TARGET_MAP = {
    "P inorg_7": "labile_pi",            # resin Pi + HCO3 Pi (available Pi)
    "P org": "labile_po",                # HCO3 Po
    "P inorg_4": "moderately_labile_pi", # OH Pi (secondary mineral P)
    "P org_2": "moderately_labile_po",   # OH Po
    "P": "primary_mineral_p",            # 1 M HCl Pi (apatite P)
    "P_7": "occluded_p",                 # total P minus extracted fractions
    "P_6": "total_p",                    # sum of fractions, else measured total
    "P org_6": "organic_p_agg",          # HCO3 Po + OH Po
}
FEATURE_MAP = {
    "pH": "ph",
    "TOC": "toc_pct",
    "TN": "tn_pct",
    "MAT_2": "mat_c",
    "MAP_2": "map_mm",
    "Aridity index": "aridity_index",
    "Elev2": "elevation_m",
    "Depth soil": "depth_cm",
    "Sand": "sand_pct",
    "Silt": "silt_pct",
    "<2 µm": "clay_pct",
    "DBD": "bulk_density_g_cm3",
    "Al": "al_dcb_mg_kg",
    "Fe": "fe_dcb_mg_kg",
    "Al_2": "al_oxalate_mg_kg",
    "Fe_2": "fe_oxalate_mg_kg",
    "Latitude 2": "latitude",
    "Longitude 2": "longitude",
}
FEATURE_SETS = {
    "core": ["ph", "toc_pct", "mat_c", "map_mm", "aridity_index",
             "elevation_m", "depth_cm"],
    # Five-variable set chosen by Leo on 2026-12-21 from the exhaustive
    # combination audit: soil chemistry plus climate, no elevation or
    # depth, 549 complete rows across 70 references.
    "core5": ["ph", "toc_pct", "mat_c", "map_mm", "aridity_index"],
    "core_clay": ["ph", "toc_pct", "mat_c", "map_mm", "aridity_index",
                  "elevation_m", "depth_cm", "clay_pct"],
    "core_tn_clay": ["ph", "toc_pct", "tn_pct", "mat_c", "map_mm",
                     "aridity_index", "elevation_m", "depth_cm", "clay_pct"],
    # Leakage-dose arm only. total_p is the sum of the target fractions,
    # so this set exists to measure inflation, never for the primary claim.
    "core_totalp": ["ph", "toc_pct", "mat_c", "map_mm", "aridity_index",
                    "elevation_m", "depth_cm", "total_p"],
    # Leakage-dose control: core features on exactly the core_totalp rows,
    # so all four dose arms share one row universe per target and the
    # grouped partitions of arms A and C coincide run by run.
    "core_common": ["ph", "toc_pct", "mat_c", "map_mm", "aridity_index",
                    "elevation_m", "depth_cm"],
}
# Extra columns that must be measured for a row to enter a feature set,
# beyond the features themselves. core_common keeps only rows where
# total_p is measured, matching core_totalp row for row.
ROW_REQUIREMENTS = {"core_common": ["total_p"]}
GROUP_COLS = ["code", "reference", "country", "site", "site_group",
              "latitude", "longitude", "coord_suspect", "country_filled"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def build(raw: pd.DataFrame) -> pd.DataFrame:
    df = pd.DataFrame()
    df["code"] = raw["Code"].astype(int)
    df["reference"] = raw["Reference"].astype(str).str.strip()
    df["country"] = raw["Country"]
    df["country_filled"] = 0
    jamaica = df["country"].isna() & (raw["Site"] == "Jamaica")
    df.loc[jamaica, "country"] = "Jamaica"
    df.loc[jamaica, "country_filled"] = 1
    df["site"] = raw["Site"]
    # Site is missing for 276 of 802 rows. The grouping key falls back to
    # reference plus rounded coordinates so those rows still group with
    # their profile companions instead of leaking as singletons.
    coord_key = (raw["Latitude 2"].round(3).astype(str) + ","
                 + raw["Longitude 2"].round(3).astype(str))
    df["site_group"] = [
        f"{ref} | {site}" if pd.notna(site) else f"{ref} | @{coord}"
        for ref, site, coord in zip(df["reference"], df["site"], coord_key)
    ]
    for raw_col, name in {**FEATURE_MAP, **TARGET_MAP}.items():
        df[name] = pd.to_numeric(raw[raw_col], errors="coerce")
    df["coord_suspect"] = (
        (df["country"] == "Germany") & (df["latitude"] > 60)
    ).astype(int)
    return df


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw", default="data/raw/phosphorus_883611.csv")
    ap.add_argument("--out-dir", default="data/processed")
    args = ap.parse_args()

    raw_path = Path(args.raw)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(raw_path)
    assert len(raw) == 802, f"expected 802 raw rows, got {len(raw)}"
    df = build(raw)

    manifest = {
        "source_doi": "10.1594/PANGAEA.883611",
        "descriptor_doi": "10.1038/sdata.2018.166",
        "raw_file": str(raw_path),
        "raw_sha256": sha256_file(raw_path),
        "raw_rows": int(len(raw)),
        "raw_columns": int(raw.shape[1]),
        "target_map_raw_to_canonical": TARGET_MAP,
        "feature_map_raw_to_canonical": FEATURE_MAP,
        "feature_sets": FEATURE_SETS,
        "row_requirements": ROW_REQUIREMENTS,
        "corrections": [
            "primary_mineral_p from raw 'P' (HCl Pi); derived 'P inorg_8' "
            "rejected, it encodes 93 missing values as zero",
            "moderately_labile_pi from raw 'P inorg_4' (OH Pi); derived "
            "'P inorg_9' rejected, it encodes 51 missing values as zero",
            "country filled as Jamaica on 2 rows, flagged country_filled",
            "7 Droe Germany rows at latitude 63.23 flagged coord_suspect, "
            "values kept unchanged",
            "Depth soil renamed depth_cm, declared unit metres in PANGAEA, "
            "values are centimetres",
        ],
        "feature_set_files": {},
    }
    targets = list(TARGET_MAP.values())
    for name, features in FEATURE_SETS.items():
        sub = df.dropna(
            subset=features + ROW_REQUIREMENTS.get(name, [])).copy()
        cols = list(dict.fromkeys(GROUP_COLS + features + targets))
        path = out_dir / f"phosphorus_{name}.csv"
        sub[cols].to_csv(path, index=False)
        manifest["feature_set_files"][name] = {
            "file": path.name,
            "sha256": sha256_file(path),
            "rows_complete_on_features": int(len(sub)),
            "features": features,
            "target_denominators": {
                t: int(sub[t].notna().sum()) for t in targets
            },
            "references": int(sub["reference"].nunique()),
            "site_groups": int(sub["site_group"].nunique()),
            "countries": int(sub["country"].nunique()),
        }
        print(f"{name:14s} rows={len(sub):4d} "
              f"targets={manifest['feature_set_files'][name]['target_denominators']}")
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print(f"Manifest written to {out_dir / 'manifest.json'}")


if __name__ == "__main__":
    main()

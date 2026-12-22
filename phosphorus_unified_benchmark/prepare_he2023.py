#!/usr/bin/env python3
"""Build canonical He et al. (2023) tables for paired replication.

Source: He et al. (2023), Global patterns and drivers of phosphorus
fractions in natural soils, Biogeosciences 20, 4147-4163,
doi:10.5194/bg-20-4147-2023. Data: He et al. (2022), Figshare,
doi:10.6084/m9.figshare.16988029, files in data/raw/he2023/.

rf.training.dat.csv (1,285 rows) is the table that trained their random
forest: six Hedley pools complete, 11 predictors with missing values
filled from gridded maps, extremes trimmed, depth up to 97.5 cm. It has
no reference column. Grouping keys are recovered by matching each row
to raw.data.CSV (1,857 rows, 274 references) on rounded coordinates,
labile Pi and total P. The match recovers all 1,285 rows, spanning 231
references, 528 sites and 69 countries (audit 2026-12-21).

Encoding, declared: weathering stage ordinal (Slightly 0,
Intermediately 1, Strongly 2), biome one-hot with seven columns. Every
model sees the identical encoded matrix. He et al. used native factor
handling in R randomForest, so exact numerical identity with their
published variance explained is not claimed; the comparison is paired
on rows, predictors and partitions.

Outputs, same complete rows in both:
  data/processed/phosphorus_he2023_11.csv          11 predictors, total P in
  data/processed/phosphorus_he2023_10_nototalp.csv 10 predictors, total P out
Complete on predictors and all six targets: 1,263 rows.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw/he2023")
OUT_DIR = Path("data/processed")

TARGET_MAP = {
    "Labile_Pi": "labile_pi",
    "Labile_Po": "labile_po",
    "Moderately_Pi": "moderately_labile_pi",
    "Moderately_Po": "moderately_labile_po",
    "Primary_P": "primary_mineral_p",
    "Occluded_P": "occluded_p",
}
NUMERIC_MAP = {
    "DEPTH": "depth_cm",
    "MAT": "mat_c",
    "MAP": "map_mm",
    "ELEVATION": "elevation_m",
    "CLAY": "clay_g_kg",
    "SAND": "sand_g_kg",
    "PH": "ph",
    "SOC": "soc_g_kg",
    "Total_P": "total_p",
}
WEATHERING = {"Slightly": 0, "Intermediately": 1, "Strongly": 2}
BIOMES = ["Boreal forest", "Desert", "Grassland", "Savanna",
          "Temperate forest", "Tropical forest", "Tundra"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def match_key(lat, lon, labile_pi, total_p):
    return list(zip(pd.Series(lat).round(3), pd.Series(lon).round(3),
                    pd.Series(labile_pi).round(2),
                    pd.Series(total_p).round(2)))


def build() -> pd.DataFrame:
    raw = pd.read_csv(RAW_DIR / "raw.data.CSV", encoding="utf-8",
                      low_memory=False)
    tr = pd.read_csv(RAW_DIR / "rf.training.dat.csv", encoding="utf-8",
                     low_memory=False)
    raw["_k"] = match_key(raw.LATITUDE, raw.LONGITUDE,
                          raw["Labile_Pi.1"], raw.Total_P)
    tr["_k"] = match_key(tr.LATITUDE, tr.LONGITUDE,
                         tr.Labile_Pi, tr.Total_P)
    groups = (raw[["_k", "REFERENCE", "SITE_ME", "COUNTRY"]]
              .drop_duplicates("_k"))
    df = tr.merge(groups, on="_k", how="left")
    assert df.REFERENCE.notna().all(), "unmatched training rows"
    assert len(df) == len(tr) == 1285

    out = pd.DataFrame()
    out["code"] = range(1, len(df) + 1)
    out["reference"] = df.REFERENCE.astype(str).str.strip()
    out["country"] = df.COUNTRY
    out["site"] = df.SITE_ME
    coord = (df.LATITUDE.round(3).astype(str) + ","
             + df.LONGITUDE.round(3).astype(str))
    out["site_group"] = [
        f"{ref} | {site}" if pd.notna(site) else f"{ref} | @{c}"
        for ref, site, c in zip(out.reference, out.site, coord)]
    out["latitude"] = df.LATITUDE
    out["longitude"] = df.LONGITUDE
    out["coord_suspect"] = 0
    out["country_filled"] = 0
    for raw_col, name in NUMERIC_MAP.items():
        out[name] = pd.to_numeric(df[raw_col], errors="coerce")
    out["weathering_stage"] = df["Weather.stage"].map(WEATHERING)
    for biome in BIOMES:
        col = "biome_" + biome.lower().replace(" ", "_")
        out[col] = (df.BIOMES == biome).astype(float)
        out.loc[df.BIOMES.isna(), col] = pd.NA
    for raw_col, name in TARGET_MAP.items():
        out[name] = pd.to_numeric(df[raw_col], errors="coerce")
    # Secondary targets of the Hou 2018 schema, for loader compatibility.
    out["organic_p_agg"] = out.labile_po + out.moderately_labile_po
    return out


FEATURES_11 = ["depth_cm", "mat_c", "map_mm", "elevation_m",
               "clay_g_kg", "sand_g_kg", "ph", "soc_g_kg",
               "weathering_stage"] + [
    "biome_" + b.lower().replace(" ", "_") for b in BIOMES] + ["total_p"]
FEATURES_10 = [f for f in FEATURES_11 if f != "total_p"]


def main() -> None:
    df = build()
    targets = list(TARGET_MAP.values())
    complete = df.dropna(subset=FEATURES_11 + targets).reset_index(drop=True)
    print(f"training rows {len(df)}, complete {len(complete)}, "
          f"references {complete.reference.nunique()}, "
          f"sites {complete.site.nunique()}, "
          f"countries {complete.country.nunique()}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {"source_doi": "10.6084/m9.figshare.16988029",
                "paper_doi": "10.5194/bg-20-4147-2023", "tables": {}}
    for name, features in [("he2023_11", FEATURES_11),
                           ("he2023_10_nototalp", FEATURES_10)]:
        path = OUT_DIR / f"phosphorus_{name}.csv"
        complete.to_csv(path, index=False)
        manifest["tables"][name] = {
            "file": path.name, "rows": int(len(complete)),
            "features": features, "sha256": sha256_file(path),
            "references": int(complete.reference.nunique())}
        print(name, len(complete), "rows,", len(features), "features")
    (OUT_DIR / "he2023_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n")
    print("Manifest written to", OUT_DIR / "he2023_manifest.json")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Global maps with TabICL on the He et al. (2023) 0.5 degree grid, v2.

Corrections over v1:
  1. Common land mask. Both variants, com_p and sem_p, predict exactly the
     same cells, complete on the eight gridded predictors and on total P.
     The spatial dose, com_p minus sem_p, is then paired cell by cell.
  2. Range audit before any prediction. Train against grid, per predictor,
     written to maps/range_audit.csv. A unit mismatch between grid and
     training table shows up here instead of inside the maps.
  3. Extrapolation flag per cell: 1 when any predictor, depth excluded,
     falls outside the training range. Depth is excluded because the
     published layers include 0 cm, just below the training minimum.
  4. One fit per variant and pool, 12 fits. Depth varies only in the query
     rows, so refitting per depth was wasted work.
  5. Pool-sum check in com_p: the six predicted pools against the grid
     total P, per depth, in maps/sum_check.csv. Independent pool models
     owe this number to the reader.
  6. Resume: existing outputs are skipped unless --force.
  7. --max-cells N takes a spread sample for a smoke run.

The published grid carries no biome or weathering stage, the same reason
their map model dropped those predictors. The map context therefore uses
the eight gridded predictors, plus total P in the com_p variant. This is a
declared difference from the benchmark design, which uses all eleven.
Training rows are complete cases on predictors and all six pools, the
same rows for both variants.

Usage:
  python3 make_maps.py --grid predictors.dat_0.5D.CSV \
      --train phosphorus_he2023_11.csv --device cuda
  python3 make_maps.py --grid predictors.dat_0.5D.CSV --max-cells 2000
Outputs maps/<pool>_<depth>_<pset>.csv with x, y, pred, extrap, plus
maps/range_audit.csv, maps/summary.csv and maps/sum_check.csv.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

TARGETS = ["labile_pi", "labile_po", "moderately_labile_pi",
           "moderately_labile_po", "primary_mineral_p", "occluded_p"]
GRID_MAP = {"SOC": "soc_g_kg", "SAND": "sand_g_kg", "CLAY": "clay_g_kg",
            "PH": "ph", "MAT": "mat_c", "MAP": "map_mm",
            "ELEVATION": "elevation_m", "DEPTH": "depth_cm",
            "Total_P": "total_p"}
BASE = ["depth_cm", "mat_c", "map_mm", "elevation_m", "clay_g_kg",
        "sand_g_kg", "ph", "soc_g_kg"]
DEPTHS = [0, 10, 20, 30, 50, 100]


def range_audit(train, land, preds):
    rows = []
    for c in preds:
        tr, gr = train[c], land[c]
        rows.append({
            "predictor": c,
            "train_min": tr.min(), "train_p01": tr.quantile(0.01),
            "train_median": tr.median(), "train_p99": tr.quantile(0.99),
            "train_max": tr.max(),
            "grid_min": gr.min(), "grid_median": gr.median(),
            "grid_max": gr.max(),
            "frac_grid_outside_train": float(
                ((gr < tr.min()) | (gr > tr.max())).mean()),
        })
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--grid", required=True)
    ap.add_argument("--train", default="phosphorus_he2023_11.csv")
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--out", default="maps")
    ap.add_argument("--batch", type=int, default=5000)
    ap.add_argument("--max-cells", type=int, default=0,
                    help="spread sample of N cells, for a smoke run")
    ap.add_argument("--force", action="store_true",
                    help="overwrite existing outputs")
    args = ap.parse_args()

    grid = pd.read_csv(args.grid).rename(columns=GRID_MAP)
    train_raw = pd.read_csv(args.train)
    missing = [c for c in BASE + ["total_p"] + TARGETS
               if c not in train_raw.columns]
    if missing:
        raise SystemExit(f"train file lacks columns: {missing}")
    missing = [c for c in ["x", "y"] + BASE + ["total_p"]
               if c not in grid.columns]
    if missing:
        raise SystemExit(f"grid file lacks columns: {missing}")

    train = train_raw.dropna(subset=BASE + ["total_p"] + TARGETS)
    print("train rows complete:", len(train), "of", len(train_raw))

    land_all = grid.dropna(subset=BASE)
    land = grid.dropna(subset=BASE + ["total_p"]).copy()
    print("land cells sem_p complete:", len(land_all),
          "| common mask with total P:", len(land),
          "| excluded only by total P:", len(land_all) - len(land))
    if args.max_cells and len(land) > args.max_cells:
        step = len(land) / args.max_cells
        idx = (np.arange(args.max_cells) * step).astype(int)
        land = land.iloc[idx].copy()
        print("smoke sample:", len(land), "cells")

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    audit = range_audit(train, land, BASE + ["total_p"])
    audit.to_csv(out / "range_audit.csv", index=False)
    print(audit.to_string(index=False))

    # Extrapolation flag, depth excluded, see module docstring.
    flag_cols = [c for c in BASE if c != "depth_cm"] + ["total_p"]
    outside = np.zeros(len(land), dtype=bool)
    for c in flag_cols:
        outside |= ((land[c] < train[c].min())
                    | (land[c] > train[c].max())).to_numpy()
    land["extrap"] = outside.astype(int)
    print("cells outside training range:", int(outside.sum()),
          "of", len(land))

    from tabicl import TabICLRegressor
    summary, sum_rows = [], []
    for pset, preds in [("com_p", BASE + ["total_p"]), ("sem_p", BASE)]:
        pool_pred = {d: {} for d in DEPTHS}
        for tg in TARGETS:
            est = TabICLRegressor(random_state=123, device=args.device)
            est.fit(train[preds], train[tg].to_numpy())
            for depth in DEPTHS:
                dest = out / f"{tg}_{depth}_{pset}.csv"
                if dest.exists() and not args.force:
                    print("skip existing", dest.name)
                    pool_pred[depth][tg] = pd.read_csv(dest)["pred"].to_numpy()
                    continue
                g = land.copy()
                g["depth_cm"] = depth
                pred = np.empty(len(g))
                for i in range(0, len(g), args.batch):
                    pred[i:i + args.batch] = np.ravel(
                        est.predict(g[preds].iloc[i:i + args.batch]))
                n_clipped = int((pred < 0).sum())
                pred = np.clip(pred, 0, None)
                pool_pred[depth][tg] = pred
                res = pd.DataFrame({"x": g.x.to_numpy(),
                                    "y": g.y.to_numpy(),
                                    "pred": pred,
                                    "extrap": g.extrap.to_numpy()})
                res.to_csv(dest, index=False)
                summary.append({
                    "pset": pset, "depth": depth, "target": tg,
                    "n_cells": len(res), "mean": res.pred.mean(),
                    "p50": res.pred.median(),
                    "p95": res.pred.quantile(0.95),
                    "max": res.pred.max(),
                    "frac_extrap": res.extrap.mean(),
                    "n_clipped_negative": n_clipped,
                })
                print(pset, depth, tg, "mean", round(res.pred.mean(), 2),
                      "p95", round(res.pred.quantile(0.95), 2),
                      "clipped", n_clipped)
        if pset == "com_p":
            total = land["total_p"].to_numpy()
            for depth in DEPTHS:
                pools = np.column_stack(
                    [pool_pred[depth][tg] for tg in TARGETS])
                ratio = pools.sum(axis=1) / total
                sum_rows.append({
                    "depth": depth, "n_cells": len(ratio),
                    "ratio_median": float(np.median(ratio)),
                    "ratio_p05": float(np.quantile(ratio, 0.05)),
                    "ratio_p95": float(np.quantile(ratio, 0.95)),
                    "frac_ratio_above_1": float((ratio > 1).mean()),
                })
                print("sum check depth", depth, "median ratio",
                      round(float(np.median(ratio)), 3),
                      "frac above 1", round(float((ratio > 1).mean()), 3))

    if summary:
        pd.DataFrame(summary).to_csv(out / "summary.csv", index=False)
    if sum_rows:
        pd.DataFrame(sum_rows).to_csv(out / "sum_check.csv", index=False)
    print("done, outputs in", out)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Map figure from make_maps_v2.py outputs.

Panels: six Hedley pools without total P at one depth, plus the spatial
dose, with minus without total P, per pool. Extrapolation cells are drawn
with reduced alpha. Usage: python3 plot_maps.py --input maps_v2 --depth 0
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

TARGETS = ["labile_pi", "labile_po", "moderately_labile_pi",
           "moderately_labile_po", "primary_mineral_p", "occluded_p"]
LABELS = {"labile_pi": "Labile Pi", "labile_po": "Labile Po",
          "moderately_labile_pi": "Moderately labile Pi",
          "moderately_labile_po": "Moderately labile Po",
          "primary_mineral_p": "Primary mineral P",
          "occluded_p": "Occluded P"}


def raster(df, col):
    p = df.pivot(index="y", columns="x", values=col).sort_index(ascending=False)
    return p.columns.to_numpy(), p.index.to_numpy(), p.to_numpy(float)


def panel(ax, df, col, cmap, vmin, vmax, title):
    x, y, z = raster(df, col)
    _, _, ex = raster(df, "extrap")
    z = np.where(ex > 0, np.nan, z)
    im = ax.pcolormesh(x, y, z, cmap=cmap, vmin=vmin, vmax=vmax,
                       shading="nearest")
    ze = np.where(ex > 0, raster(df, col)[2], np.nan)
    ax.pcolormesh(x, y, ze, cmap=cmap, vmin=vmin, vmax=vmax,
                  shading="nearest", alpha=0.35)
    ax.set_title(title, fontsize=10)
    ax.set_xlim(-180, 180); ax.set_ylim(-60, 85)
    ax.set_xticks([]); ax.set_yticks([])
    return im


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", default="maps_v2")
    ap.add_argument("--depth", type=int, default=0)
    args = ap.parse_args()
    inp = Path(args.input)

    fig, axes = plt.subplots(6, 2, figsize=(13, 15))
    for i, tg in enumerate(TARGETS):
        sem = pd.read_csv(inp / f"{tg}_{args.depth}_sem_p.csv")
        com = pd.read_csv(inp / f"{tg}_{args.depth}_com_p.csv")
        dose = sem.copy(); dose["pred"] = com.pred - sem.pred
        vmax = sem.pred.quantile(0.99)
        im = panel(axes[i, 0], sem, "pred", "viridis", 0, vmax,
                   f"{LABELS[tg]}, without total P (mg/kg)")
        fig.colorbar(im, ax=axes[i, 0], shrink=0.8)
        lim = dose.pred.abs().quantile(0.99)
        im = panel(axes[i, 1], dose, "pred", "RdBu_r", -lim, lim,
                   f"{LABELS[tg]}, dose with minus without total P")
        fig.colorbar(im, ax=axes[i, 1], shrink=0.8)
    fig.suptitle(f"TabICL Hedley pools at {args.depth} cm; pale cells "
                 "outside training range", fontsize=13)
    fig.tight_layout()
    for ext in ["png", "pdf"]:
        fig.savefig(inp / f"maps_depth{args.depth}.{ext}", dpi=200,
                    bbox_inches="tight")
    print("saved", inp / f"maps_depth{args.depth}.png")


if __name__ == "__main__":
    main()

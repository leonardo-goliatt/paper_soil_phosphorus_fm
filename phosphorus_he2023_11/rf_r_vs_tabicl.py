#!/usr/bin/env python3
"""RF em R (configuracao de He et al. 2023) contra TabICL, mesmos folds.

Entrada: phosphorus_he2023_11.csv. Alvos sem log, em mg/kg.
RF: randomForest, ntree=500, mtry=3, 11 preditores (bioma como um fator).

Uso:
  python3 rf_r_vs_tabicl.py --split random
  python3 rf_r_vs_tabicl.py --split reference   # agrupado por estudo
  python3 rf_r_vs_tabicl.py --no-tabicl         # so o RF
"""
import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold, KFold

TARGETS = ["labile_pi", "labile_po", "moderately_labile_pi",
           "moderately_labile_po", "primary_mineral_p", "occluded_p"]
PREDS = ["depth_cm", "mat_c", "map_mm", "elevation_m", "clay_g_kg",
         "sand_g_kg", "ph", "soc_g_kg", "weathering_stage", "biome", "total_p"]

R_CODE = r'''
suppressMessages(library(randomForest))
args <- commandArgs(trailingOnly = TRUE)
d <- read.csv(args[1], stringsAsFactors = TRUE)
d$weathering_stage <- factor(d$weathering_stage)
preds <- strsplit(args[3], ",")[[1]]
targets <- strsplit(args[4], ",")[[1]]
out <- data.frame()
for (tg in targets) {
  y <- d[[tg]]
  set.seed(123)
  full <- randomForest(x = d[, preds], y = y, ntree = 500, mtry = 3)
  p <- numeric(nrow(d))
  for (k in sort(unique(d$fold))) {
    tr <- d$fold != k
    set.seed(123 + k)
    m <- randomForest(x = d[tr, preds], y = y[tr], ntree = 500, mtry = 3)
    p[!tr] <- predict(m, d[!tr, preds])
  }
  out <- rbind(out, data.frame(row = d$row, target = tg, pred_rf = p,
                               oob_r2 = tail(full$rsq, 1)))
  cat("RF pronto:", tg, "\n")
}
write.csv(out, args[2], row.names = FALSE)
'''


def load(path):
    d = pd.read_csv(path)
    onehot = [c for c in d.columns if c.startswith("biome_")]
    if not (d[onehot].sum(axis=1) == 1).all():
        raise SystemExit("Cada linha precisa de exatamente um bioma.")
    d["biome"] = d[onehot].idxmax(axis=1).str.replace("biome_", "")
    d["row"] = np.arange(len(d))
    return d


def scores(y, p):
    y, p = np.asarray(y, float), np.asarray(p, float)
    return {"r2": 1 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2),
            "rmse": float(np.sqrt(np.mean((y - p) ** 2))),
            "mae": float(np.mean(np.abs(y - p)))}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", default="phosphorus_he2023_11.csv")
    ap.add_argument("--split", choices=["random", "reference"], default="random")
    ap.add_argument("--targets", nargs="+", default=TARGETS, choices=TARGETS)
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--device", default=None, help="cpu ou cuda")
    ap.add_argument("--no-tabicl", action="store_true")
    ap.add_argument("--out", default="results_rf_tabicl")
    args = ap.parse_args()

    if shutil.which("Rscript") is None:
        raise SystemExit("Rscript nao encontrado. Instale o R.")
    if not args.no_tabicl:
        from tabicl import TabICLRegressor

    d = load(args.data)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rows, preds_all = [], []

    for rep in range(args.repeats):
        if args.split == "random":
            splits = KFold(5, shuffle=True, random_state=123 + rep).split(d)
        else:
            splits = GroupKFold(5, shuffle=True, random_state=123 + rep).split(
                d, groups=d["reference"])
        d["fold"] = 0
        for k, (_, te) in enumerate(splits, 1):
            d.loc[te, "fold"] = k

        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "rf.R").write_text(R_CODE)
            d[PREDS + args.targets + ["fold", "row"]].to_csv(
                tmp / "in.csv", index=False)
            subprocess.run(["Rscript", str(tmp / "rf.R"), str(tmp / "in.csv"),
                            str(tmp / "out.csv"), ",".join(PREDS),
                            ",".join(args.targets)], check=True)
            rf = pd.read_csv(tmp / "out.csv")

        X = d[PREDS].copy()
        for c in ("weathering_stage", "biome"):
            X[c] = X[c].astype(str).astype("category")

        for tg in args.targets:
            r = rf[rf.target == tg].sort_values("row")
            pred = {"RF_R": r.pred_rf.to_numpy()}
            if not args.no_tabicl:
                pred["TabICL"] = np.full(len(d), np.nan)
                for k in range(1, 6):
                    tr, te = d.fold != k, d.fold == k
                    kw = {"random_state": 123}
                    if args.device:
                        kw["device"] = args.device
                    model = TabICLRegressor(**kw)
                    model.fit(X[tr], d.loc[tr, tg].to_numpy())
                    pred["TabICL"][te.to_numpy()] = np.ravel(model.predict(X[te]))
                    print(f"TabICL pronto: {tg} fold {k}/5")
            for name, p in pred.items():
                preds_all.append(pd.DataFrame({
                    "repeat": rep, "target": tg, "model": name, "row": d.row,
                    "reference": d.reference, "fold": d.fold,
                    "y_true": d[tg], "y_pred": p}))
                for k in range(1, 6):
                    m = (d.fold == k).to_numpy()
                    rows.append({"repeat": rep, "target": tg, "model": name,
                                 "fold": k, "n_test": int(m.sum()),
                                 "n_train": int((~m).sum()),
                                 **scores(d[tg][m], p[m]),
                                 "oob_r2_rf": r.oob_r2.iloc[0]
                                 if name == "RF_R" else np.nan})

    res = pd.DataFrame(rows)
    res.to_csv(out / f"per_fold_{args.split}.csv", index=False)
    pd.concat(preds_all).to_csv(out / f"predictions_{args.split}.csv",
                                index=False)
    summary = res.groupby(["target", "model"])[
        ["r2", "rmse", "mae", "oob_r2_rf"]].mean()
    summary.to_csv(out / f"summary_{args.split}.csv")
    print(f"\nSplit {args.split}: media dos folds")
    print(summary.round(3).to_string())


if __name__ == "__main__":
    main()

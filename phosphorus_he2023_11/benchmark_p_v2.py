#!/usr/bin/env python3
"""RF em R (config. de He et al. 2023), TabICL e TabPFN, nos mesmos folds.

Grava um par de CSVs por (split, preditores, modelo), entao os modelos podem
ser rodados separadamente. Os folds sao iguais aos de rf_r_vs_tabicl.py.

Exemplos:
  python3 benchmark_p_v2.py --split random --models tabpfn
  python3 benchmark_p_v2.py --split random --no-total-p
  python3 benchmark_p_v2.py --split country --models rf tabicl tabpfn
"""
import argparse
import json
import platform
import shutil
import subprocess
import tempfile
from importlib import metadata
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold, KFold

TARGETS = ["labile_pi", "labile_po", "moderately_labile_pi",
           "moderately_labile_po", "primary_mineral_p", "occluded_p"]
PREDS = ["depth_cm", "mat_c", "map_mm", "elevation_m", "clay_g_kg",
         "sand_g_kg", "ph", "soc_g_kg", "weathering_stage", "biome", "total_p"]
CATS = ["weathering_stage", "biome"]
NAMES = {"rf": "RF_R", "tabicl": "TabICL", "tabpfn": "TabPFN"}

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
    cat("RF pronto:", tg, "fold", k, "\n")
  }
  out <- rbind(out, data.frame(row = d$row, target = tg, pred = p,
                               oob_r2 = tail(full$rsq, 1)))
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


def make_folds(d, split, rep):
    if split == "random":
        it = KFold(5, shuffle=True, random_state=123 + rep).split(d)
    else:
        it = GroupKFold(5, shuffle=True, random_state=123 + rep).split(
            d, groups=d[split])
    fold = np.zeros(len(d), int)
    for k, (_, te) in enumerate(it, 1):
        fold[te] = k
    return fold


def run_rf(d, preds, targets):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "rf.R").write_text(R_CODE)
        d[preds + targets + ["fold", "row"]].to_csv(tmp / "in.csv",
                                                    index=False)
        subprocess.run(["Rscript", str(tmp / "rf.R"), str(tmp / "in.csv"),
                        str(tmp / "out.csv"), ",".join(preds),
                        ",".join(targets)], check=True)
        return pd.read_csv(tmp / "out.csv")


def run_fm(model, d, preds, target, device):
    # categoricas como codigos inteiros
    X = d[preds].copy()
    for c in CATS:
        X[c] = X[c].astype("category").cat.codes
    kw = {"random_state": 123}
    if device:
        kw["device"] = device
    pred = np.full(len(d), np.nan)
    for k in range(1, 6):
        tr, te = (d.fold != k).to_numpy(), (d.fold == k).to_numpy()
        if model == "tabicl":
            from tabicl import TabICLRegressor
            # mesmo formato de entrada da primeira versao do script
            Xi = d[preds].copy()
            for c in CATS:
                Xi[c] = Xi[c].astype(str).astype("category")
            est, data = TabICLRegressor(**kw), Xi
        else:
            from tabpfn import TabPFNRegressor
            idx = [preds.index(c) for c in CATS]
            est = TabPFNRegressor(categorical_features_indices=idx, **kw)
            data = X
        est.fit(data[tr], d.loc[tr, target].to_numpy())
        pred[te] = np.ravel(est.predict(data[te]))
        print(f"{NAMES[model]} pronto: {target} fold {k}/5")
    return pred


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", default="phosphorus_he2023_11.csv")
    ap.add_argument("--split", choices=["random", "reference", "country"],
                    default="random")
    ap.add_argument("--models", nargs="+", choices=list(NAMES),
                    default=list(NAMES))
    ap.add_argument("--targets", nargs="+", default=TARGETS, choices=TARGETS)
    ap.add_argument("--no-total-p", action="store_true")
    ap.add_argument("--repeats", type=int, default=5)
    ap.add_argument("--device", default=None, help="cpu ou cuda")
    ap.add_argument("--out", default="results_rf_tabicl")
    args = ap.parse_args()

    if "rf" in args.models and shutil.which("Rscript") is None:
        raise SystemExit("Rscript nao encontrado. Instale o R.")

    d = load(args.data)
    preds = [p for p in PREDS if not (args.no_total_p and p == "total_p")]
    pset = "sem_p" if args.no_total_p else "com_p"
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    for model in args.models:
        rows, preds_all = [], []
        for rep in range(args.repeats):
            d["fold"] = make_folds(d, args.split, rep)
            rf = (run_rf(d, preds, args.targets) if model == "rf" else None)
            for tg in args.targets:
                oob = np.nan
                if model == "rf":
                    r = rf[rf.target == tg].sort_values("row")
                    p, oob = r.pred.to_numpy(), r.oob_r2.iloc[0]
                else:
                    p = run_fm(model, d, preds, tg, args.device)
                preds_all.append(pd.DataFrame({
                    "repeat": rep, "target": tg, "model": NAMES[model],
                    "row": d.row, "reference": d.reference, "fold": d.fold,
                    "y_true": d[tg], "y_pred": p}))
                for k in range(1, 6):
                    m = (d.fold == k).to_numpy()
                    y, yp = d[tg].to_numpy()[m], p[m]
                    rows.append({
                        "repeat": rep, "target": tg, "model": NAMES[model],
                        "fold": k, "n_test": int(m.sum()),
                        "n_train": int((~m).sum()),
                        "r2": 1 - np.sum((y - yp) ** 2)
                        / np.sum((y - y.mean()) ** 2),
                        "rmse": float(np.sqrt(np.mean((y - yp) ** 2))),
                        "mae": float(np.mean(np.abs(y - yp))),
                        "oob_r2_rf": oob})
        tag = f"{args.split}__{pset}__{NAMES[model]}"
        res = pd.DataFrame(rows)
        res.to_csv(out / f"per_fold_{tag}.csv", index=False)
        pd.concat(preds_all).to_csv(out / f"predictions_{tag}.csv",
                                    index=False)
        versions = {"python": platform.python_version()}
        for pkg in ["numpy", "pandas", "scikit-learn", "tabicl", "tabpfn",
                    "torch"]:
            try:
                versions[pkg] = metadata.version(pkg)
            except metadata.PackageNotFoundError:
                pass
        (out / f"versions_{tag}.json").write_text(
            json.dumps(versions, indent=2))
        print(f"\n{tag}: R2 medio")
        print(res.groupby("target").r2.mean().round(3).to_string())


if __name__ == "__main__":
    main()

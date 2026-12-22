#!/usr/bin/env python3
"""RF de He et al. (2023), em R, contra TabICL, nas mesmas linhas e folds.

1. O R (randomForest) faz o na.omit por pool, o OOB como no script de He
   e o 5-fold, e grava dados, fold e predicoes em CSV.
2. O Python le esse CSV e roda o TabICL nos mesmos folds, sem log1p.

Uso:
  python3 tabicl_vs_rf_he.py --data rf.training.dat.csv --targets Labile_Pi
"""
import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

PREDS = ["DEPTH", "MAT", "MAP", "ELEVATION", "CLAY", "SAND", "PH", "SOC",
         "Weather.stage", "BIOMES", "Total_P"]

R_CODE = r'''
suppressMessages(library(randomForest))
args    <- commandArgs(trailingOnly = TRUE)
infile  <- args[1]
outdir  <- args[2]
targets <- args[-(1:2)]

rf.dat <- read.csv(infile, stringsAsFactors = TRUE)
preds <- c(%s)
missing <- setdiff(c(preds, targets), names(rf.dat))
if (length(missing) > 0)
  stop("Colunas ausentes: ", paste(missing, collapse = ", "),
       "\nColunas do CSV: ", paste(names(rf.dat), collapse = ", "))

for (tg in targets) {
  d <- na.omit(rf.dat[, c(preds, tg)])
  y <- d[[tg]]

  # modelo completo, como no script de He
  set.seed(123)
  m <- randomForest(reformulate(preds, tg), data = d, ntree = 500,
                    mtry = 3, importance = TRUE)

  set.seed(123)
  fold <- sample(rep(1:5, length.out = nrow(d)))
  p <- numeric(nrow(d))
  for (k in 1:5) {
    tr <- fold != k
    mk <- randomForest(x = d[tr, preds], y = y[tr], ntree = 500, mtry = 3)
    p[!tr] <- predict(mk, d[!tr, preds])
  }
  d$fold <- fold
  d$pred_rf <- p
  d$oob_r2 <- tail(m$rsq, 1)
  write.csv(d, file.path(outdir, paste0(tg, ".csv")), row.names = FALSE)
  cat(tg, ": RF pronto, n =", nrow(d), "\n")
}
''' % ", ".join(f'"{c}"' for c in PREDS)


def r2(y, p):
    y, p = np.asarray(y, float), np.asarray(p, float)
    return 1 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2)


def rmse(y, p):
    return float(np.sqrt(np.mean((np.asarray(y) - np.asarray(p)) ** 2)))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", default="rf.training.dat.csv")
    ap.add_argument("--targets", nargs="+", default=["Labile_Pi"])
    ap.add_argument("--device", default=None, help="cpu ou cuda")
    ap.add_argument("--out", default="results_he")
    args = ap.parse_args()

    if shutil.which("Rscript") is None:
        raise SystemExit("Rscript nao encontrado. Instale o R.")
    data = Path(args.data).resolve()
    if not data.is_file():
        raise SystemExit(f"Arquivo nao encontrado: {data}")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "rf_he.R"
        script.write_text(R_CODE)
        subprocess.run(["Rscript", str(script), str(data), str(out.resolve()),
                        *args.targets], check=True)

    from tabicl import TabICLRegressor

    rows = []
    for tg in args.targets:
        d = pd.read_csv(out / f"{tg}.csv")
        d["pred_tabicl"] = np.nan
        for k in range(1, 6):
            tr, te = d.fold != k, d.fold == k
            kw = {"random_state": 123}
            if args.device:
                kw["device"] = args.device
            model = TabICLRegressor(**kw)
            model.fit(d.loc[tr, PREDS], d.loc[tr, tg].to_numpy())
            d.loc[te, "pred_tabicl"] = np.ravel(model.predict(d.loc[te, PREDS]))
            y = d.loc[te, tg]
            for name, col in (("RF_He", "pred_rf"), ("TabICL", "pred_tabicl")):
                rows.append({"target": tg, "fold": k, "model": name,
                             "n_test": int(te.sum()),
                             "r2": r2(y, d.loc[te, col]),
                             "rmse": rmse(y, d.loc[te, col]),
                             "oob_r2_rf": d.oob_r2.iloc[0]})
            print(f"{tg}: TabICL fold {k}/5 pronto")
        d.to_csv(out / f"{tg}.csv", index=False)

    res = pd.DataFrame(rows)
    res.to_csv(out / "per_fold.csv", index=False)
    summary = res.groupby(["target", "model"])[["r2", "rmse", "oob_r2_rf"]].mean()
    summary.to_csv(out / "summary.csv")
    print("\nMedia dos 5 folds (oob_r2_rf vale so para o RF):")
    print(summary.round(3))


if __name__ == "__main__":
    main()

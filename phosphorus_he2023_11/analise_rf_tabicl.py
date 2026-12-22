#!/usr/bin/env python3
"""Estatistica e graficos para as saidas de rf_r_vs_tabicl.py.

Le per_fold_<split>.csv e predictions_<split>.csv (random e/ou reference).

Uso:
  python3 analise_rf_tabicl.py --input results_rf_tabicl
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

SPLITS = ["random", "reference"]
MODELS = ["RF_R", "TabICL"]
COLORS = {"RF_R": "#7f7f7f", "TabICL": "#1f77b4"}


def r2(y, p):
    y, p = np.asarray(y, float), np.asarray(p, float)
    return 1 - np.sum((y - p) ** 2) / np.sum((y - y.mean()) ** 2)


def holm(p):
    p = np.asarray(p, float)
    order = np.argsort(p)
    adj = np.maximum.accumulate((len(p) - np.arange(len(p))) * p[order])
    out = np.empty(len(p))
    out[order] = np.minimum(adj, 1)
    return out


def paired_stats(folds, split):
    """TabICL - RF_R por fold, com a correcao de Nadeau-Bengio."""
    rows = []
    for target, g in folds.groupby("target"):
        for metric in ["r2", "rmse", "mae"]:
            w = g.pivot(index=["repeat", "fold"], columns="model",
                        values=metric)
            d = (w["TabICL"] - w["RF_R"]).dropna().to_numpy()
            J = len(d)
            ratio = (g.n_test / g.n_train).mean()
            se = np.sqrt((1 / J + ratio) * d.var(ddof=1))
            h = stats.t.ppf(0.975, J - 1) * se
            better = d > 0 if metric == "r2" else d < 0
            rows.append({
                "split": split, "target": target, "metric": metric,
                "rf": w["RF_R"].mean(), "tabicl": w["TabICL"].mean(),
                "delta": d.mean(), "ci95_low": d.mean() - h,
                "ci95_high": d.mean() + h, "wins": int(better.sum()),
                "n_pairs": J, "p_nb": 2 * stats.t.sf(abs(d.mean() / se), J - 1),
            })
    out = pd.DataFrame(rows)
    # Holm dentro de cada metrica (um teste por pool)
    out["p_holm"] = out.groupby("metric")["p_nb"].transform(holm)
    return out


def save(fig, path):
    fig.tight_layout()
    fig.savefig(f"{path}.png", dpi=300)
    fig.savefig(f"{path}.pdf")
    plt.close(fig)


def plot_r2(folds, split, out):
    g = folds.groupby(["target", "model"])["r2"]
    mean = g.mean().unstack()[MODELS]
    sd = g.std().unstack()[MODELS]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    mean.plot.bar(yerr=sd, ax=ax, capsize=3,
                  color=[COLORS[m] for m in MODELS])
    ax.set_xlabel("")
    ax.set_ylabel("R2 (media e desvio entre folds)")
    ax.set_title(f"Split {split}")
    ax.tick_params(axis="x", rotation=30)
    save(fig, out / f"r2_{split}")


def plot_delta(table, out):
    t = table[table.metric == "r2"]
    targets = sorted(t.target.unique())
    splits = [s for s in SPLITS if s in set(t.split)]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for i, s in enumerate(splits):
        u = t[t.split == s].set_index("target").reindex(targets)
        y = np.arange(len(targets)) + (i - (len(splits) - 1) / 2) * 0.2
        ax.errorbar(u.delta, y,
                    xerr=[u.delta - u.ci95_low, u.ci95_high - u.delta],
                    fmt="o", capsize=3, label=s)
    ax.axvline(0, color="black", lw=1, ls="--")
    ax.set_yticks(np.arange(len(targets)), targets)
    ax.set_xlabel("Delta R2, TabICL - RF (IC 95% corrigido)")
    ax.legend(title="split")
    save(fig, out / "delta_r2")


def plot_scatter(preds, split, out):
    # media das repeticoes por linha
    m = preds.groupby(["target", "model", "row"])[["y_true", "y_pred"]].mean()
    targets = sorted(preds.target.unique())
    fig, axes = plt.subplots(len(targets), 2,
                             figsize=(7, 3.2 * len(targets)), squeeze=False)
    for i, tg in enumerate(targets):
        for j, model in enumerate(MODELS):
            d = m.loc[(tg, model)]
            ax = axes[i, j]
            ax.scatter(d.y_true + 1, d.y_pred + 1, s=6, alpha=0.4,
                       color=COLORS[model])
            hi = max(d.y_true.max(), d.y_pred.max()) + 1
            ax.plot([1, hi], [1, hi], "k--", lw=1)
            ax.set_xscale("log")
            ax.set_yscale("log")
            ax.set_title(f"{tg} - {model}")
            ax.set_xlabel("observado + 1 (mg/kg)")
            ax.set_ylabel("predito + 1 (mg/kg)")
    save(fig, out / f"scatter_{split}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", default="results_rf_tabicl")
    args = ap.parse_args()
    inp = Path(args.input)
    out = inp / "analise"
    out.mkdir(parents=True, exist_ok=True)

    tables, pooled = [], []
    for split in SPLITS:
        f_fold = inp / f"per_fold_{split}.csv"
        f_pred = inp / f"predictions_{split}.csv"
        if not f_fold.exists() or not f_pred.exists():
            print(f"Split {split}: arquivos nao encontrados, pulando.")
            continue
        folds, preds = pd.read_csv(f_fold), pd.read_csv(f_pred)
        if set(MODELS) - set(folds.model):
            print(f"Split {split}: falta um dos modelos, pulando.")
            continue
        tables.append(paired_stats(folds, split))
        for (rep, tg, model), g in preds.groupby(["repeat", "target", "model"]):
            pooled.append({"split": split, "repeat": rep, "target": tg,
                           "model": model, "r2_pooled": r2(g.y_true, g.y_pred)})
        plot_r2(folds, split, out)
        plot_scatter(preds, split, out)

    if not tables:
        raise SystemExit("Nada para analisar.")
    table = pd.concat(tables, ignore_index=True)
    table.to_csv(out / "estatistica_pareada.csv", index=False)
    pd.DataFrame(pooled).groupby(["split", "target", "model"])[
        "r2_pooled"].mean().to_csv(out / "r2_pooled.csv")
    plot_delta(table, out)
    print(table[table.metric == "r2"].round(4).to_string(index=False))
    print(f"\nSaidas em {out}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Analise de benchmark_p_v2.py e tambem das saidas antigas (RF + TabICL).

Uso:
  python3 analise_p_v2.py --input results_rf_tabicl
"""
import argparse
from itertools import combinations
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ORDER = ["RF_R", "TabICL", "TabPFN"]
COLORS = {"RF_R": "#7f7f7f", "TabICL": "#1f77b4", "TabPFN": "#d62728"}
KEY = ["split", "pset", "model", "repeat", "target"]


def read_all(inp, kind):
    frames = []
    # arquivos mais antigos primeiro: em duplicatas, vale o mais novo
    for f in sorted(inp.glob(f"{kind}_*.csv"), key=lambda p: p.stat().st_mtime):
        parts = f.stem[len(kind) + 1:].split("__")
        x = pd.read_csv(f)
        x["split"] = parts[0]
        x["pset"] = parts[1] if len(parts) > 1 else "com_p"
        frames.append(x)
    if not frames:
        raise SystemExit(f"Nenhum arquivo {kind}_*.csv em {inp}")
    unit = "fold" if kind == "per_fold" else "row"
    return pd.concat(frames, ignore_index=True).drop_duplicates(
        KEY + [unit], keep="last")


def check_folds(preds):
    """Todos os modelos precisam ter usado os mesmos folds."""
    n = preds.groupby(["split", "pset", "target", "repeat", "row"]).fold
    if (n.nunique() > 1).any():
        raise SystemExit("Folds diferentes entre modelos. Rode de novo com "
                         "o mesmo CSV, --repeats e versao do scikit-learn.")


def holm(p):
    p = np.asarray(p, float)
    order = np.argsort(p)
    adj = np.maximum.accumulate((len(p) - np.arange(len(p))) * p[order])
    out = np.empty(len(p))
    out[order] = np.minimum(adj, 1)
    return out


def nb(a, b, ratio):
    """a, b: Series indexadas por (repeat, fold). Retorna a - b."""
    d = (a - b).dropna().to_numpy()
    J = len(d)
    if J < 2:
        return None
    se = np.sqrt((1 / J + ratio) * d.var(ddof=1))
    h = stats.t.ppf(0.975, J - 1) * se
    p = 2 * stats.t.sf(abs(d.mean() / se), J - 1) if se > 0 else 1.0
    return {"delta": d.mean(), "ci95_low": d.mean() - h,
            "ci95_high": d.mean() + h, "n_pairs": J, "p_nb": p,
            "frac_delta_pos": float((d > 0).mean())}


def compare(folds, group_cols, by):
    """Compara os niveis de `by` dentro de cada grupo, pareando por fold."""
    rows = []
    for key, g in folds.groupby(group_cols):
        ratio = (g.n_test / g.n_train).mean()
        for metric in ["r2", "rmse", "mae"]:
            w = g.pivot(index=["repeat", "fold"], columns=by, values=metric)
            levels = [c for c in ORDER + ["com_p", "sem_p"] if c in w.columns]
            for b, a in combinations(levels, 2):
                s = nb(w[a], w[b], ratio)
                if s:
                    rows.append({**dict(zip(group_cols, key)),
                                 "comparacao": f"{a} - {b}",
                                 "metric": metric, **s})
    out = pd.DataFrame(rows)
    if len(out):
        fam = [c for c in group_cols if c != "target"] + ["metric"]
        out["p_holm"] = out.groupby(fam).p_nb.transform(holm)
    return out


def extra_metrics(preds):
    """CCC, R, bias and calibration slope per repeat, pooled over folds.

    Computed from saved predictions, no model rerun. One row per
    (split, pset, model, repeat, target); calibration slope is the OLS
    slope of observed on predicted, below 1 means compressed extremes.
    """
    rows = []
    keys = ["split", "pset", "model", "repeat", "target"]
    for key, g in preds.groupby(keys):
        y, yp = g.y_true.to_numpy(float), g.y_pred.to_numpy(float)
        r = float(np.corrcoef(y, yp)[0, 1]) if yp.std() > 0 else np.nan
        ccc = (2 * r * y.std(ddof=1) * yp.std(ddof=1)
               / (y.var(ddof=1) + yp.var(ddof=1) + (y.mean() - yp.mean()) ** 2))
        slope = (float(np.polyfit(yp, y, 1)[0]) if yp.std() > 0 else np.nan)
        rows.append({**dict(zip(keys, key)), "n": len(y), "ccc": float(ccc),
                     "r": r, "bias": float((yp - y).mean()),
                     "calib_slope": slope,
                     "n_test": len(y) / 5, "n_train": len(y) * 4 / 5})
    return pd.DataFrame(rows)


def compare_extra(extra, group_cols, by):
    """Same paired Nadeau-Bengio machinery for the extra metrics."""
    rows = []
    for key, g in extra.groupby(group_cols):
        ratio = (g.n_test / g.n_train).mean()
        for metric in ["ccc", "r", "bias", "calib_slope"]:
            w = g.pivot(index="repeat", columns=by, values=metric)
            levels = [c for c in ORDER + ["com_p", "sem_p"] if c in w.columns]
            for b, a in combinations(levels, 2):
                s = nb(w[a], w[b], ratio)
                if s:
                    rows.append({**dict(zip(group_cols, key)),
                                 "comparacao": f"{a} - {b}",
                                 "metric": metric, **s})
    out = pd.DataFrame(rows)
    if len(out):
        fam = [c for c in group_cols if c != "target"] + ["metric"]
        out["p_holm"] = out.groupby(fam).p_nb.transform(holm)
    return out


def save(fig, path):
    fig.tight_layout()
    fig.savefig(f"{path}.png", dpi=300, bbox_inches="tight")
    fig.savefig(f"{path}.pdf", bbox_inches="tight")
    plt.close(fig)


def plot_r2(folds, out):
    for (split, pset), g in folds.groupby(["split", "pset"]):
        t = g.groupby(["target", "model"]).r2
        cols = [m for m in ORDER if m in set(g.model)]
        fig, ax = plt.subplots(figsize=(10, 4.5))
        t.mean().unstack()[cols].plot.bar(
            yerr=t.std().unstack()[cols], ax=ax, capsize=3,
            color=[COLORS[m] for m in cols])
        ax.set_xlabel("")
        ax.set_ylabel("R2 (media e desvio entre folds)")
        ax.set_title(f"split {split}, {pset}")
        ax.tick_params(axis="x", rotation=30)
        save(fig, out / f"r2_{split}_{pset}")


def plot_delta(table, out):
    t = table[table.metric == "r2"]
    for comp, g in t.groupby("comparacao"):
        targets = sorted(g.target.unique())
        groups = list(g.groupby(["split", "pset"]))
        fig, ax = plt.subplots(figsize=(8, 1.2 + 0.8 * len(targets)))
        step = 0.8 / len(groups)
        for i, ((split, pset), u) in enumerate(groups):
            u = u.set_index("target").reindex(targets)
            y = np.arange(len(targets)) + (i - (len(groups) - 1) / 2) * step
            ax.errorbar(u.delta, y, capsize=2, fmt="o",
                        xerr=[u.delta - u.ci95_low, u.ci95_high - u.delta],
                        label=f"{split}, {pset}")
        ax.axvline(0, color="black", lw=1, ls="--")
        ax.set_yticks(np.arange(len(targets)), targets)
        ax.set_xlabel(f"Delta R2: {comp} (IC 95% corrigido)")
        ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left")
        save(fig, out / f"delta_r2_{comp.replace(' - ', '_menos_')}")


def plot_scatter(preds, out):
    for (split, pset), g in preds.groupby(["split", "pset"]):
        m = g.groupby(["target", "model", "row"])[["y_true", "y_pred"]].mean()
        targets = sorted(g.target.unique())
        models = [x for x in ORDER if x in set(g.model)]
        fig, axes = plt.subplots(len(targets), len(models), squeeze=False,
                                 figsize=(3.5 * len(models),
                                          3.2 * len(targets)))
        for i, tg in enumerate(targets):
            for j, model in enumerate(models):
                ax = axes[i, j]
                ax.set_title(f"{tg} - {model}")
                if (tg, model) not in m.index.droplevel("row"):
                    continue
                d = m.loc[(tg, model)]
                x, y = d.y_true + 1, d.y_pred.clip(lower=0) + 1
                ax.scatter(x, y, s=6, alpha=0.4, color=COLORS[model])
                hi = max(x.max(), y.max())
                ax.plot([1, hi], [1, hi], "k--", lw=1)
                ax.set_xscale("log")
                ax.set_yscale("log")
                ax.set_xlabel("observado + 1 (mg/kg)")
                ax.set_ylabel("predito + 1 (mg/kg)")
        save(fig, out / f"scatter_{split}_{pset}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", default="results_rf_tabicl")
    args = ap.parse_args()
    inp = Path(args.input)
    out = inp / "analise_v2"
    out.mkdir(parents=True, exist_ok=True)

    folds, preds = read_all(inp, "per_fold"), read_all(inp, "predictions")
    check_folds(preds)

    models = compare(folds, ["split", "pset", "target"], "model")
    models.to_csv(out / "modelos_pareados.csv", index=False)
    totalp = compare(folds, ["split", "model", "target"], "pset")
    totalp.to_csv(out / "efeito_total_p.csv", index=False)

    extra = extra_metrics(preds)
    extra.to_csv(out / "metricas_extra.csv", index=False)
    extra_models = compare_extra(extra, ["split", "pset", "target"], "model")
    extra_models.to_csv(out / "metricas_pareadas.csv", index=False)
    extra_totalp = compare_extra(extra, ["split", "model", "target"], "pset")
    extra_totalp.to_csv(out / "efeito_total_p_extra.csv", index=False)
    if len(extra_models):
        print(extra_models[extra_models.metric == "ccc"]
              .round(4).to_string(index=False))

    r2 = folds.groupby(["target", "split", "pset", "model"]).r2.mean()
    r2.unstack(["split", "pset"]).round(4).to_csv(out / "r2_resumo.csv")

    plot_r2(folds, out)
    plot_scatter(preds, out)
    if len(models):
        plot_delta(models, out)
        print(models[models.metric == "r2"].round(4).to_string(index=False))
    print(f"\nSaidas em {out}")


if __name__ == "__main__":
    main()

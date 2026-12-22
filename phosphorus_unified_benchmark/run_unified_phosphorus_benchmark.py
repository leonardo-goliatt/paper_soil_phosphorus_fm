#!/usr/bin/env python3
"""Unified single-output benchmark for soil phosphorus Hedley fractions.

Protocol inherited from the pedotransfer benchmark, data swapped:
ElasticNet, KNN, SVR, XGBoost, RandomForest and ExtraTrees get
Bayesian HPO inside each outer training set. The two tree ensembles
were added on 2026-12-21, after the leakage dose closed, because
random forest is the classical benchmark of the Hedley literature
(He et al. 2023) and a reviewer would ask for it. They run into the
same result directories with --models rf extratrees, on the identical
splits, so existing JSONs stay untouched. TabICL is pretrained and
fixed, no dataset-specific HPO.
A training-mean dummy anchors every task. No MLP, by design decision
recorded in docs/PROTOCOL.md. One model per target.

Outer splits are grouped, identical for every model in a task:
  --split reference  GroupShuffleSplit by source publication (default)
  --split site       GroupShuffleSplit by site group
  --split country    GroupShuffleSplit by country
  --split loco       leave-one-country-out, countries with >= 10 rows
  --split random     row shuffle, leakage-dose arm only

Exact repeated predictor vectors are unioned into the grouping, so an
identical twin never straddles train and test under a grouped split.
Targets train on log1p by default (--target-transform none to disable);
metrics are reported on the original mg/kg scale and on log1p scale.
Each fit writes one rich JSON with hashes, indices, codes, groups,
HPO record, predictions, metrics and timings. Valid existing JSONs are
skipped, interrupted runs resume.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import TransformedTargetRegressor
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.linear_model import ElasticNet
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold, GroupShuffleSplit, KFold
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR

from data_loader import PRIMARY_TARGETS, SPECS, TARGETS, load_task

MODELS = ["dummy", "elasticnet", "knn", "svr", "xgb", "rf", "rf_he",
          "extratrees", "tabicl", "tabpfn"]
# He et al. (2023) recipe, closest scikit-learn equivalent, no HPO.
# R randomForest defaults: ntree 500, mtry 3 (theirs), nodesize 5 for
# regression, bootstrap sample of size n with replacement. nodesize is
# the minimum terminal node size, splitting stops at nodes with at most
# 5 samples; it is not min_samples_leaf 5, which would force every leaf
# to hold 5. Closest equivalent: min_samples_split 6, leaves free.
# Remaining differences, declared: biome one-hot against native factor
# splits, log1p target against original scale, holdout against their
# out-of-bag and cross-validation estimates.
RF_HE_PARAMS = {"n_estimators": 500, "max_features": 3,
                "min_samples_split": 6}


def jdefault(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, np.ndarray):
        return x.tolist()
    raise TypeError(type(x).__name__)


def split_hash(train_idx, test_idx):
    h = hashlib.sha256()
    h.update(np.asarray(train_idx, dtype=np.int64).tobytes())
    h.update(b"|")
    h.update(np.asarray(test_idx, dtype=np.int64).tobytes())
    return h.hexdigest()


def exact_x_keys(X):
    return pd.util.hash_pandas_object(pd.DataFrame(X), index=False).to_numpy()


def merged_groups(X, base_groups):
    """Union base groups that share an exact predictor vector."""
    parent = {}

    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    keys = exact_x_keys(X)
    first_group_for_key = {}
    for key, group in zip(keys, base_groups):
        group = str(group)
        find(group)
        if key in first_group_for_key:
            union(first_group_for_key[key], group)
        else:
            first_group_for_key[key] = group
    return np.array([find(str(g)) for g in base_groups])


def outer_splits(task, split, runs, test_size=0.30):
    """Yield (run, seed, train_idx, test_idx, group_label)."""
    X, n = task["X"], task["n_rows"]
    idx = np.arange(n)
    if split == "random":
        rng_master = np.random.default_rng(20261221)
        for run in range(runs):
            seed = 20261221 + run
            perm = np.random.default_rng(seed).permutation(idx)
            cut = int(round(n * (1 - test_size)))
            yield run, seed, np.sort(perm[:cut]), np.sort(perm[cut:]), "random"
        return
    if split == "loco":
        countries = task["groups"]["country"]
        eligible = [c for c in sorted(set(countries))
                    if (countries == c).sum() >= 10]
        for run, country in enumerate(eligible):
            test = idx[countries == country]
            train = idx[countries != country]
            yield run, 20261221, train, test, f"loco:{country}"
        return
    groups = merged_groups(X, task["groups"][split])
    if len(np.unique(groups)) < 5:
        raise ValueError(f"split {split}: only "
                         f"{len(np.unique(groups))} groups")
    for run in range(runs):
        seed = 20261221 + run
        gss = GroupShuffleSplit(n_splits=1, test_size=test_size,
                                random_state=seed)
        train, test = next(gss.split(X, groups=groups))
        yield run, seed, np.sort(train), np.sort(test), split


def ccc(y, p):
    y, p = np.asarray(y, float), np.asarray(p, float)
    if len(y) < 2 or np.std(y) == 0 or np.std(p) == 0:
        return None
    r = np.corrcoef(y, p)[0, 1]
    return float(2 * r * np.std(y) * np.std(p)
                 / (np.var(y) + np.var(p) + (np.mean(y) - np.mean(p)) ** 2))


def metrics(y, p):
    return {
        "r2": float(r2_score(y, p)),
        "rmse": float(mean_squared_error(y, p) ** 0.5),
        "mae": float(mean_absolute_error(y, p)),
        "bias": float(np.mean(np.asarray(p) - np.asarray(y))),
        "pearson_r": float(np.corrcoef(y, p)[0, 1])
        if len(y) > 1 and np.std(y) > 0 and np.std(p) > 0 else None,
        "ccc": ccc(y, p),
    }


def suggest(trial, model):
    if model == "elasticnet":
        return dict(alpha=trial.suggest_float("alpha", 1e-6, 10, log=True),
                    l1_ratio=trial.suggest_float("l1_ratio", 0, 1))
    if model == "knn":
        return dict(n_neighbors=trial.suggest_int("n_neighbors", 2, 40),
                    weights=trial.suggest_categorical(
                        "weights", ["uniform", "distance"]),
                    p=trial.suggest_int("p", 1, 2))
    if model == "svr":
        return dict(C=trial.suggest_float("C", 1e-3, 1e3, log=True),
                    epsilon=trial.suggest_float("epsilon", 1e-4, 1, log=True),
                    gamma=trial.suggest_float("gamma", 1e-5, 10, log=True),
                    kernel="rbf")
    if model == "xgb":
        return dict(n_estimators=trial.suggest_int("n_estimators", 100, 1200),
                    max_depth=trial.suggest_int("max_depth", 2, 10),
                    learning_rate=trial.suggest_float(
                        "learning_rate", 1e-3, 0.3, log=True),
                    subsample=trial.suggest_float("subsample", 0.5, 1),
                    colsample_bytree=trial.suggest_float(
                        "colsample_bytree", 0.5, 1),
                    min_child_weight=trial.suggest_float(
                        "min_child_weight", 1e-2, 20, log=True),
                    reg_alpha=trial.suggest_float("reg_alpha", 1e-8, 10,
                                                  log=True),
                    reg_lambda=trial.suggest_float("reg_lambda", 1e-8, 100,
                                                   log=True))
    if model in {"rf", "extratrees"}:
        # n_estimators capped at 500: at n near 330 training rows the
        # variance gain beyond that is negligible and HPO cost is not.
        return dict(n_estimators=trial.suggest_int("n_estimators", 100, 500),
                    max_depth=trial.suggest_categorical(
                        "max_depth", [None, 4, 6, 8, 12, 16]),
                    min_samples_leaf=trial.suggest_int(
                        "min_samples_leaf", 1, 20),
                    min_samples_split=trial.suggest_int(
                        "min_samples_split", 2, 20),
                    max_features=trial.suggest_float(
                        "max_features", 0.3, 1.0))
    raise KeyError(model)


def make_sklearn(model, params, seed):
    if model == "elasticnet":
        reg = ElasticNet(max_iter=20000, random_state=seed, **params)
        return Pipeline([("scale", StandardScaler()), ("reg", reg)])
    if model == "knn":
        return Pipeline([("scale", StandardScaler()),
                         ("reg", KNeighborsRegressor(**params))])
    if model == "svr":
        return Pipeline([("scale", StandardScaler()), ("reg", SVR(**params))])
    if model == "xgb":
        from xgboost import XGBRegressor
        return XGBRegressor(objective="reg:squarederror", random_state=seed,
                            n_jobs=1, tree_method="hist", **params)
    if model in {"rf", "rf_he"}:
        return RandomForestRegressor(random_state=seed, n_jobs=1, **params)
    if model == "extratrees":
        return ExtraTreesRegressor(random_state=seed, n_jobs=1, **params)
    raise KeyError(model)


def wrap_target(est, transform):
    if transform == "log1p":
        return TransformedTargetRegressor(
            regressor=est,
            func=np.log1p, inverse_func=np.expm1)
    return est


def fit_predict(Xtr, ytr, Xte, model, params, seed, opts):
    start = time.perf_counter()
    if model == "dummy":
        pred = np.full(len(Xte), float(np.mean(ytr)))
        return pred, time.perf_counter() - start, 0.0
    if model in {"tabicl", "tabpfn"}:
        if model == "tabicl":
            from tabicl import TabICLRegressor as FMRegressor
        else:
            from tabpfn import TabPFNRegressor as FMRegressor
        y_fit = np.log1p(ytr) if opts.target_transform == "log1p" else ytr
        kwargs = {"random_state": seed}
        if opts.device:
            kwargs["device"] = opts.device
        try:
            est = FMRegressor(**kwargs)
        except TypeError:
            kwargs.pop("device", None)
            est = FMRegressor(**kwargs)
        est.fit(Xtr, y_fit)
        fit_t = time.perf_counter() - start
        start = time.perf_counter()
        pred = np.asarray(est.predict(Xte)).ravel()
        if opts.target_transform == "log1p":
            pred = np.expm1(pred)
        return pred, fit_t, time.perf_counter() - start
    est = wrap_target(make_sklearn(model, params, seed), opts.target_transform)
    est.fit(Xtr, ytr)
    fit_t = time.perf_counter() - start
    start = time.perf_counter()
    pred = np.asarray(est.predict(Xte)).ravel()
    return pred, fit_t, time.perf_counter() - start


def cv_score(X, y, groups, model, params, seed, folds, opts):
    n_groups = len(np.unique(groups))
    if n_groups >= 3:
        splits = list(GroupKFold(n_splits=min(folds, n_groups))
                      .split(X, y, groups))
    else:
        splits = list(KFold(n_splits=folds, shuffle=True,
                            random_state=seed).split(X))
    vals = []
    for tr, va in splits:
        if model == "knn" and params["n_neighbors"] > len(tr):
            raise ValueError("KNN exceeds fold size")
        pred, _, _ = fit_predict(X[tr], y[tr], X[va], model, params,
                                 seed, opts)
        vals.append(r2_score(np.log1p(y[va]), np.log1p(np.clip(pred, 0, None)))
                    if opts.target_transform == "log1p"
                    else r2_score(y[va], pred))
    score = float(np.mean(vals))
    if not np.isfinite(score):
        raise ValueError("Nonfinite CV score")
    return score


def tune(X, y, groups, model, seed, trials, folds, opts):
    import optuna
    optuna.logging.set_verbosity(optuna.logging.WARNING)

    def objective(trial):
        return cv_score(X, y, groups, model, suggest(trial, model),
                        seed, folds, opts)

    study = optuna.create_study(
        direction="maximize", sampler=optuna.samplers.TPESampler(seed=seed))
    start = time.perf_counter()
    study.optimize(objective, n_trials=trials, catch=(ValueError,))
    return study.best_params, float(study.best_value), \
        time.perf_counter() - start


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--processed-dir", default="data/processed")
    ap.add_argument("--out", default="results/json")
    ap.add_argument("--feature-sets", nargs="+", default=["core"],
                    choices=list(SPECS))
    ap.add_argument("--targets", nargs="+", default=list(PRIMARY_TARGETS),
                    choices=list(TARGETS))
    ap.add_argument("--split", default="reference",
                    choices=["reference", "site", "country", "loco",
                             "random"])
    ap.add_argument("--runs", type=int, default=20)
    ap.add_argument("--trials", type=int, default=30)
    ap.add_argument("--inner-folds", type=int, default=5)
    ap.add_argument("--models", nargs="+", default=MODELS, choices=MODELS)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--target-transform", default="log1p",
                    choices=["log1p", "none"])
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    import importlib
    import importlib.metadata as md
    needed = set()
    for fm in ("tabicl", "tabpfn"):
        if fm in args.models:
            needed.add(fm)
    if "xgb" in args.models:
        needed.add("xgboost")
    if set(args.models) - {"tabicl", "tabpfn", "dummy", "rf_he"}:
        needed.add("optuna")
    for mod in needed:
        importlib.import_module(mod)

    versions = {}
    for name in ["numpy", "pandas", "scikit-learn", "scipy", "optuna",
                 "xgboost", "tabicl", "tabpfn", "torch"]:
        try:
            versions[name] = md.version(name)
        except md.PackageNotFoundError:
            pass
    config = {
        "split": args.split, "trials": args.trials,
        "inner_folds": args.inner_folds, "device": args.device,
        "target_transform": args.target_transform,
        "platform": platform.platform(), "versions": versions,
        "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    for feature_set in args.feature_sets:
        for target in args.targets:
            task = load_task(feature_set, target, args.processed_dir)
            base_groups = (task["groups"][args.split]
                           if args.split in task["groups"]
                           else task["groups"]["reference"])
            groups_all = merged_groups(task["X"], base_groups)
            for run, seed, tr, te, label in outer_splits(
                    task, args.split, args.runs):
                sh = split_hash(tr, te)
                for model in args.models:
                    fn = out / (f"{feature_set}__{target}__{args.split}"
                                f"__run{run:02d}__{model}.json")
                    if fn.exists() and not args.force:
                        try:
                            old = json.loads(fn.read_text())
                            if (old.get("config") == config
                                    and old.get("dataset_sha256")
                                    == task["file_sha256"]
                                    and old.get("split", {}).get("hash") == sh):
                                print("SKIP", fn.name)
                                continue
                            raise RuntimeError(
                                f"Incompatible existing result: {fn}; "
                                "use a new directory or --force")
                        except (ValueError, OSError):
                            pass
                    started = time.perf_counter()
                    hpo, best = None, {}
                    if model == "rf_he":
                        best = dict(RF_HE_PARAMS)
                    elif model not in {"tabicl", "tabpfn", "dummy"}:
                        best, best_cv, hpo_t = tune(
                            task["X"][tr], task["y"][tr], groups_all[tr],
                            model, seed, args.trials, args.inner_folds, args)
                        hpo = {"method": "Optuna-TPE",
                               "n_trials": args.trials,
                               "inner_folds": args.inner_folds,
                               "objective": "mean_inner_grouped_cv_r2_log1p"
                               if args.target_transform == "log1p"
                               else "mean_inner_grouped_cv_r2",
                               "best_score": best_cv, "seconds": hpo_t}
                    pred, fit_t, infer_t = fit_predict(
                        task["X"][tr], task["y"][tr], task["X"][te],
                        model, best, seed, args)
                    pred = np.clip(np.asarray(pred, float), 0, None)
                    y_test = task["y"][te]
                    rec = {
                        "schema_version": "phosphorus-1.0",
                        "config": config,
                        "feature_set": feature_set,
                        "target": target,
                        "dataset_file": task["path"],
                        "dataset_sha256": task["file_sha256"],
                        "feature_names": task["feature_names"],
                        "model": model, "run": run, "seed": seed,
                        "split": {
                            "scheme": args.split, "label": label,
                            "train_idx": tr.tolist(), "test_idx": te.tolist(),
                            "train_codes": task["codes"][tr].tolist(),
                            "test_codes": task["codes"][te].tolist(),
                            "hash": sh,
                            "grouped_by_exact_x_union": args.split != "random",
                            "n_train": int(len(tr)), "n_test": int(len(te)),
                            "n_groups_train": int(
                                len(np.unique(groups_all[tr]))),
                            "n_groups_test": int(
                                len(np.unique(groups_all[te]))),
                        },
                        "hpo": hpo, "best_hyperparameters": best,
                        "y_true": y_test.tolist(),
                        "y_pred": pred.tolist(),
                        "metrics": metrics(y_test, pred),
                        "metrics_log1p": metrics(np.log1p(y_test),
                                                 np.log1p(pred)),
                        "timing": {
                            "fit_seconds": fit_t,
                            "inference_seconds": infer_t,
                            "total_seconds": time.perf_counter() - started,
                        },
                    }
                    tmp = fn.with_suffix(".tmp")
                    tmp.write_text(json.dumps(rec, indent=2, default=jdefault,
                                              allow_nan=False))
                    tmp.replace(fn)
                    print("OK", fn.name,
                          "r2_log1p=", round(rec["metrics_log1p"]["r2"], 3))


if __name__ == "__main__":
    main()

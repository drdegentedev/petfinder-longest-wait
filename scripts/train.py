"""Cross-validate the logistic model by rescuer; with --export, fit on all rows and write the site files.

Usage: python scripts/train.py [--export WEB_DIR] [--data path/to/train.csv]
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from petfund.model import design_matrix, fit_inputs, fit_softmax, predict_proba
from petfund.need import SPEED_DAYS, expected_days
from petfund.validation import group_folds, log_loss

DEFAULT_PATH = "data/petfinder-adoption-prediction/train/train.csv"
N_CLASSES = len(SPEED_DAYS)
NUMERIC = [(s, "log1p") for s in ("Age", "Quantity", "Fee", "PhotoAmt", "VideoAmt", "DescriptionWords")] + [
    (s, "identity") for s in ("HasName", "PhotoAny", "IsFree")
]
ONEHOT = [
    (s, 50)
    for s in (
        "Type", "Gender", "MaturitySize", "FurLength", "Vaccinated", "Dewormed", "Sterilized",
        "Health", "State", "Breed1", "Breed2", "Color1", "Color2",
    )
]
L2_GRID = (1e-2, 1e-3, 1e-4)
RAW_FIELDS = [
    "Type", "Age", "Breed1", "Breed2", "Gender", "Color1", "Color2", "Color3", "MaturitySize", "FurLength",
    "Vaccinated", "Dewormed", "Sterilized", "Health", "Quantity", "Fee", "State", "VideoAmt", "PhotoAmt",
]


def fit(df, l2):
    inputs = fit_inputs(df, NUMERIC, ONEHOT)
    coef, intercept = fit_softmax(design_matrix(inputs, df), df["AdoptionSpeed"].to_numpy(), N_CLASSES, l2)
    return {"inputs": inputs, "coef": coef.tolist(), "intercept": intercept.tolist()}


def cross_validate(df, folds, l2):
    probs = np.empty((len(df), N_CLASSES))
    for fold in np.unique(folds):
        probs[folds == fold] = predict_proba(fit(df[folds != fold], l2), df[folds == fold])
    return probs


def synthetic_listings(df, n, seed):
    """Listings whose every field is drawn independently, so none is a row of the dataset."""
    rng = np.random.default_rng(seed)
    out = pd.DataFrame({f: rng.choice(df[f].to_numpy(), size=n) for f in RAW_FIELDS})
    out["Name"] = [("", "Pet %d" % i)[i % 3 > 0] for i in range(n)]
    out["Description"] = [" ".join(["word"] * int(k)) for k in rng.integers(0, 120, size=n)]
    return out


def cv_report(df):
    """Print cross-validated quality for each l2 and return the best l2."""
    y = df["AdoptionSpeed"].to_numpy()
    folds = group_folds(df["RescuerID"].to_numpy(), n_folds=5, seed=0)
    true_days = np.asarray(SPEED_DAYS)[y]

    results = {}
    for l2 in L2_GRID:
        probs = cross_validate(df, folds, l2)
        results[l2] = probs
        per_fold = [log_loss(y[folds == f], probs[folds == f]) for f in np.unique(folds)]
        mae = np.abs(expected_days(probs) - true_days).mean()
        print(f"l2={l2:g} log loss={log_loss(y, probs):.4f} folds={np.round(per_fold, 4).tolist()} MAE days={mae:.1f}")

    best = min(results, key=lambda l2: log_loss(y, results[l2]))
    probs = results[best]
    print(f"best l2={best:g}; calibration of P(band 4), deciles of prediction: predicted -> observed")
    order = np.argsort(probs[:, 4])
    for chunk in np.array_split(order, 10):
        print(f"  {probs[chunk, 4].mean():.3f} -> {(y[chunk] == 4).mean():.3f}")
    top = order[-len(df) // 5 :]
    print(f"top 20% by predicted P(band 4): share truly not adopted in 100 days = {(y[top] == 4).mean():.3f}")

    return best


def export(df, l2, web_dir):
    """Fit on every row and write the model and the synthetic parity cases the site tests against."""
    model = {"version": 1, "speed_days": list(SPEED_DAYS), **fit(df, l2)}
    cases = synthetic_listings(df, n=50, seed=0)
    case_probs = predict_proba(model, cases)
    fixture = {
        "cases": [
            {"listing": listing, "probs": p.tolist(), "expected_days": float(expected_days(p))}
            for listing, p in zip(json.loads(cases.to_json(orient="records")), case_probs)
        ]
    }
    (web_dir / "fixtures").mkdir(parents=True, exist_ok=True)
    (web_dir / "model.json").write_text(json.dumps(model), encoding="utf-8")
    (web_dir / "fixtures" / "parity.json").write_text(json.dumps(fixture), encoding="utf-8")
    print(f"exported model ({len(model['coef'][0])} inputs) and {len(cases)} parity cases to {web_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default=DEFAULT_PATH)
    parser.add_argument("--export", type=Path)
    args = parser.parse_args()
    data = pd.read_csv(args.data)
    best_l2 = cv_report(data)
    if args.export:
        export(data, best_l2, args.export)

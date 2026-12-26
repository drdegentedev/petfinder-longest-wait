"""Experiment: gradient-boosted trees against the logistic model, same folds by rescuer.

Usage: python scripts/experiment_trees.py [path/to/train.csv]
"""

import sys

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

from petfund.model import DERIVED
from petfund.need import SPEED_DAYS, expected_days
from petfund.validation import group_folds, log_loss

DEFAULT_PATH = "data/petfinder-adoption-prediction/train/train.csv"
RAW = [
    "Type", "Age", "Breed1", "Breed2", "Gender", "Color1", "Color2", "Color3", "MaturitySize", "FurLength",
    "Vaccinated", "Dewormed", "Sterilized", "Health", "Quantity", "Fee", "State", "VideoAmt", "PhotoAmt",
]
CONFIGS = {
    "shallow lr=0.05": dict(learning_rate=0.05, max_iter=300, max_leaf_nodes=8, l2_regularization=1.0),
    "medium lr=0.05": dict(learning_rate=0.05, max_iter=300, max_leaf_nodes=16, min_samples_leaf=40),
    "medium lr=0.03": dict(learning_rate=0.03, max_iter=600, max_leaf_nodes=16, min_samples_leaf=40, l2_regularization=1.0),
}


def main(path):
    df = pd.read_csv(path)
    y = df["AdoptionSpeed"].to_numpy()
    X = df[RAW].assign(**{name: fn(df) for name, fn in DERIVED.items()}).to_numpy(dtype=float)
    folds = group_folds(df["RescuerID"].to_numpy(), n_folds=5, seed=0)
    true_days = np.asarray(SPEED_DAYS)[y]

    for name, params in CONFIGS.items():
        probs = np.empty((len(df), len(SPEED_DAYS)))
        iterations = []
        for fold in np.unique(folds):
            train, test = folds != fold, folds == fold
            model = HistGradientBoostingClassifier(
                early_stopping=True, validation_fraction=0.15, n_iter_no_change=20, random_state=0, **params
            ).fit(X[train], y[train])
            probs[test] = model.predict_proba(X[test])
            iterations.append(model.n_iter_)
        per_fold = [log_loss(y[folds == f], probs[folds == f]) for f in np.unique(folds)]
        top = np.argsort(probs[:, 4])[-len(df) // 5 :]
        print(
            f"{name}: log loss={log_loss(y, probs):.4f} folds={np.round(per_fold, 4).tolist()} "
            f"MAE days={np.abs(expected_days(probs) - true_days).mean():.1f} "
            f"top20% band4={(y[top] == 4).mean():.3f} iters={iterations}"
        )


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PATH)

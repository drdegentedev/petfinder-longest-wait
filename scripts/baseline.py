"""Floor any model has to beat: class frequencies learned on the other folds.

Usage: python scripts/baseline.py [path/to/train.csv]
"""

import sys

import numpy as np
import pandas as pd

from petfund.need import SPEED_DAYS, expected_days
from petfund.validation import group_folds, log_loss

DEFAULT_PATH = "data/petfinder-adoption-prediction/train/train.csv"
N_CLASSES = len(SPEED_DAYS)


def class_frequencies(y):
    return np.bincount(y, minlength=N_CLASSES) / len(y)


def baseline_report(df):
    y = df["AdoptionSpeed"].to_numpy()
    folds = group_folds(df["RescuerID"].to_numpy(), n_folds=5, seed=0)

    global_probs = np.empty((len(df), N_CLASSES))
    by_type_probs = np.empty((len(df), N_CLASSES))
    for fold in np.unique(folds):
        train, test = folds != fold, folds == fold
        global_probs[test] = class_frequencies(y[train])
        for pet_type in df["Type"].unique():
            of_type = (df["Type"] == pet_type).to_numpy()
            by_type_probs[test & of_type] = class_frequencies(y[train & of_type])

    print(f"rows={len(df)} rescuers={df['RescuerID'].nunique()} pets={df['PetID'].nunique()}")
    print("class share:", np.round(class_frequencies(y), 3).tolist())
    print("rows per fold:", np.bincount(folds).tolist())
    print(f"log loss, uniform:        {np.log(N_CLASSES):.4f}")
    print(f"log loss, global prior:   {log_loss(y, global_probs):.4f}")
    print(f"log loss, prior by Type:  {log_loss(y, by_type_probs):.4f}")
    days = expected_days(by_type_probs)
    true_days = np.asarray(SPEED_DAYS)[y]
    print(f"MAE of expected days, prior by Type: {np.abs(days - true_days).mean():.1f}")


if __name__ == "__main__":
    baseline_report(pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PATH))

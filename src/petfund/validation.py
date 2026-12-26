"""Validation that does not leak a rescuer's habits between train and test."""

import numpy as np


def group_folds(groups, n_folds, seed):
    """Fold index per row; every group lands whole in one fold, folds balanced by rows."""
    groups = np.asarray(groups)
    names, inverse, counts = np.unique(groups, return_inverse=True, return_counts=True)
    order = np.random.default_rng(seed).permutation(len(names))
    order = order[np.argsort(-counts[order], kind="stable")]
    fold_of_group = np.empty(len(names), dtype=int)
    sizes = np.zeros(n_folds, dtype=int)
    for g in order:
        fold = int(sizes.argmin())
        fold_of_group[g] = fold
        sizes[fold] += counts[g]
    return fold_of_group[inverse]


def log_loss(y, probs):
    """Mean negative log-probability given to the true class."""
    probs = np.asarray(probs, dtype=float)
    picked = probs[np.arange(len(y)), np.asarray(y)]
    return float(-np.log(np.clip(picked, 1e-15, 1.0)).mean())

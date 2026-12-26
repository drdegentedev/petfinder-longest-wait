import numpy as np
import pytest

from petfund.validation import group_folds, log_loss


def _groups():
    rng = np.random.default_rng(0)
    return rng.integers(0, 60, size=1000).astype(str)


def test_no_group_is_split_across_folds():
    groups = _groups()
    folds = group_folds(groups, n_folds=5, seed=1)
    for group in np.unique(groups):
        assert len(np.unique(folds[groups == group])) == 1


def test_every_row_gets_a_fold_and_folds_are_balanced():
    folds = group_folds(_groups(), n_folds=5, seed=1)
    counts = np.bincount(folds, minlength=5)
    assert counts.sum() == 1000
    assert counts.min() > 150


def test_folds_are_reproducible_and_seed_dependent():
    groups = _groups()
    np.testing.assert_array_equal(group_folds(groups, 5, seed=1), group_folds(groups, 5, seed=1))
    assert not np.array_equal(group_folds(groups, 5, seed=1), group_folds(groups, 5, seed=2))


def test_log_loss_of_uniform_prediction_is_log_of_class_count():
    y = np.array([0, 1, 2, 3, 4])
    probs = np.full((5, 5), 0.2)
    assert log_loss(y, probs) == pytest.approx(np.log(5))


def test_log_loss_of_perfect_prediction_is_zero():
    y = np.array([0, 4])
    probs = np.eye(5)[y]
    assert log_loss(y, probs) == pytest.approx(0.0, abs=1e-9)

import json

import numpy as np
import pandas as pd
import pytest

from petfund.model import design_matrix, fit_inputs, fit_softmax, predict_proba


def _listings(**columns):
    base = {"Name": ["Rex", ""], "Description": ["good dog here", None], "Fee": [0, 50], "PhotoAmt": [3, 0]}
    base.update(columns)
    return pd.DataFrame(base)


def test_numeric_input_is_transformed_then_standardized():
    inputs = [{"kind": "numeric", "source": "Age", "transform": "log1p", "mean": 1.0, "std": 2.0}]
    X = design_matrix(inputs, _listings(Age=[0, 9]))
    np.testing.assert_allclose(X[:, 0], [(0 - 1) / 2, (np.log(10) - 1) / 2])


def test_onehot_input_gives_zeros_for_unknown_level():
    inputs = [{"kind": "onehot", "source": "Type", "levels": [1, 2]}]
    X = design_matrix(inputs, _listings(Type=[2, 7]))
    np.testing.assert_array_equal(X, [[0, 1], [0, 0]])


def test_derived_sources_follow_the_contract():
    inputs = [
        {"kind": "numeric", "source": source, "transform": "identity", "mean": 0.0, "std": 1.0}
        for source in ("DescriptionWords", "HasName", "PhotoAny", "IsFree")
    ]
    X = design_matrix(inputs, _listings())
    np.testing.assert_array_equal(X, [[3, 1, 1, 1], [0, 0, 0, 0]])


def test_unknown_source_is_an_error():
    inputs = [{"kind": "numeric", "source": "Nope", "transform": "identity", "mean": 0.0, "std": 1.0}]
    with pytest.raises(KeyError):
        design_matrix(inputs, _listings())


def test_fit_inputs_learns_scale_and_frequent_levels():
    df = _listings(Age=[0, 9], Breed1=[5, 6])
    df = pd.concat([df, df, df.iloc[[0]]], ignore_index=True)  # Breed 5 x3, Breed 6 x2
    inputs = fit_inputs(df, numeric=[("Age", "log1p")], onehot=[("Breed1", 3)])
    assert inputs[0]["mean"] == pytest.approx(np.log1p(df["Age"]).mean())
    assert inputs[1] == {"kind": "onehot", "source": "Breed1", "levels": [5]}
    assert design_matrix(inputs, df)[:, 0].std() == pytest.approx(1.0)


def _toy_problem():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(600, 2))
    y = np.where(X[:, 0] > 0.5, 4, np.where(X[:, 1] > 0, 2, 0))
    return X, y


def test_softmax_learns_a_separable_toy_problem():
    X, y = _toy_problem()
    coef, intercept = fit_softmax(X, y, n_classes=5, l2=1e-3)
    model = {"coef": coef, "intercept": intercept}
    predicted = (X @ np.asarray(coef).T + intercept).argmax(axis=1)
    assert coef.shape == (5, 2)
    assert (predicted == y).mean() > 0.95
    assert model["intercept"][1] < model["intercept"][0]  # class 1 never occurs


def test_predict_proba_survives_a_json_round_trip():
    df = _listings(Age=[0, 9], Type=[1, 2])
    inputs = fit_inputs(df, numeric=[("Age", "log1p")], onehot=[("Type", 1)])
    rng = np.random.default_rng(1)
    model = {"inputs": inputs, "coef": rng.normal(size=(5, 3)).tolist(), "intercept": [0.0] * 5}
    probs = predict_proba(model, df)
    np.testing.assert_allclose(probs.sum(axis=1), 1.0)
    np.testing.assert_allclose(predict_proba(json.loads(json.dumps(model)), df), probs)

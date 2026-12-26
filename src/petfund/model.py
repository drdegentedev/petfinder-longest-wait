"""Multinomial logistic model whose whole definition is the dict in docs/model-json.md."""

import numpy as np
from scipy.optimize import minimize
from scipy.special import log_softmax, softmax

TRANSFORMS = {"identity": lambda x: x, "log1p": np.log1p}

DERIVED = {
    "DescriptionWords": lambda df: df["Description"].fillna("").str.split().str.len(),
    "HasName": lambda df: (df["Name"].fillna("").str.strip() != "").astype(int),
    "PhotoAny": lambda df: (df["PhotoAmt"] > 0).astype(int),
    "IsFree": lambda df: (df["Fee"] == 0).astype(int),
}


def _source(df, name):
    values = DERIVED[name](df) if name in DERIVED else df[name]
    return values.to_numpy()


def _transformed(df, source, transform):
    return TRANSFORMS[transform](_source(df, source).astype(float))


def fit_inputs(df, numeric, onehot):
    """Input specs from training rows: numeric as (source, transform), onehot as (source, min_count)."""
    inputs = []
    for source, transform in numeric:
        x = _transformed(df, source, transform)
        inputs.append(
            {"kind": "numeric", "source": source, "transform": transform, "mean": float(x.mean()), "std": float(x.std())}
        )
    for source, min_count in onehot:
        levels, counts = np.unique(_source(df, source), return_counts=True)
        inputs.append({"kind": "onehot", "source": source, "levels": levels[counts >= min_count].tolist()})
    return inputs


def design_matrix(inputs, df):
    columns = []
    for spec in inputs:
        if spec["kind"] == "numeric":
            x = _transformed(df, spec["source"], spec["transform"])
            columns.append(((x - spec["mean"]) / spec["std"])[:, None])
        else:
            x = _source(df, spec["source"])
            columns.append((x[:, None] == np.asarray(spec["levels"])[None, :]).astype(float))
    return np.hstack(columns)


def fit_softmax(X, y, n_classes, l2):
    """Coefficients (n_classes x n_inputs) and intercepts minimizing mean log loss + l2 * |coef|^2."""
    n, d = X.shape
    onehot = np.eye(n_classes)[y]

    def objective(params):
        coef, intercept = params[: n_classes * d].reshape(n_classes, d), params[n_classes * d :]
        logits = X @ coef.T + intercept
        loss = -(onehot * log_softmax(logits, axis=1)).sum() / n + l2 * (coef**2).sum()
        error = (softmax(logits, axis=1) - onehot) / n
        return loss, np.concatenate([(error.T @ X + 2 * l2 * coef).ravel(), error.sum(axis=0)])

    result = minimize(objective, np.zeros(n_classes * (d + 1)), jac=True, method="L-BFGS-B")
    return result.x[: n_classes * d].reshape(n_classes, d), result.x[n_classes * d :]


def predict_proba(model, df):
    X = design_matrix(model["inputs"], df)
    return softmax(X @ np.asarray(model["coef"]).T + np.asarray(model["intercept"]), axis=1)

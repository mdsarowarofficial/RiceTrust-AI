"""SHAP helpers that work for a Pipeline(StandardScaler, model)."""
import numpy as np
import pandas as pd
import shap

from . import config as C

TREE_NAMES = ("RandomForestClassifier", "XGBClassifier")


def _split_pipe(pipe):
    return pipe.named_steps["sc"], pipe.named_steps["m"]


def make_explainer(pipe, X_background, n_background=300):
    """Returns (explainer, transform_fn). Tree models use TreeExplainer; others use model-agnostic Explainer."""
    sc, model = _split_pipe(pipe)
    bg = X_background.sample(min(n_background, len(X_background)), random_state=C.SEED)
    bg_t = pd.DataFrame(sc.transform(bg), columns=bg.columns)
    if type(model).__name__ in TREE_NAMES:
        exp = shap.TreeExplainer(model)
    elif type(model).__name__ == "LogisticRegression":
        exp = shap.LinearExplainer(model, bg_t)
    else:
        bg_small = shap.sample(bg_t, 100, random_state=C.SEED)
        exp = shap.Explainer(lambda d: model.predict_proba(d)[:, 1], bg_small)
    return exp, lambda X: pd.DataFrame(sc.transform(X), columns=X.columns)


def shap_values(explainer, transform, X):
    """Returns shap.Explanation for the positive class with ORIGINAL (unscaled) values in .data for display."""
    Xt = transform(X)
    ex = explainer(Xt)
    vals = ex.values
    base = ex.base_values
    if vals.ndim == 3:  # (n, f, classes) -> positive class
        vals, base = vals[:, :, 1], base[:, 1] if np.ndim(base) > 1 else base
    return shap.Explanation(values=vals, base_values=base, data=X.values, feature_names=list(X.columns))

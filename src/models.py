"""Model definitions (all wrapped in Pipelines so scaling is fit on train only) + CV helpers."""
import time
import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import StratifiedKFold, cross_validate
from xgboost import XGBClassifier

from . import config as C


def get_models() -> dict:
    s = C.SEED
    return {
        "LogisticRegression": Pipeline([("sc", StandardScaler()), ("m", LogisticRegression(max_iter=2000, random_state=s))]),
        "KNN": Pipeline([("sc", StandardScaler()), ("m", KNeighborsClassifier(n_neighbors=15))]),
        "SVM": Pipeline([("sc", StandardScaler()), ("m", SVC(probability=True, random_state=s))]),
        "RandomForest": Pipeline([("sc", StandardScaler()), ("m", RandomForestClassifier(n_estimators=300, random_state=s, n_jobs=-1))]),
        "XGBoost": Pipeline([("sc", StandardScaler()), ("m", XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.1,
                                                                            eval_metric="logloss", random_state=s, n_jobs=-1))]),
        "MLP": Pipeline([("sc", StandardScaler()), ("m", MLPClassifier(hidden_layer_sizes=(32, 16), max_iter=500, random_state=s))]),
    }


def cv_report(model, X, y, folds=C.CV_FOLDS):
    """5-fold stratified CV on TRAIN only. Returns dict of mean/std per metric."""
    cv = StratifiedKFold(n_splits=folds, shuffle=True, random_state=C.SEED)
    t = time.time()
    r = cross_validate(model, X, y, cv=cv, scoring={"acc": "accuracy", "f1": "f1", "auc": "roc_auc"}, n_jobs=1)
    out = {"train_time_s": round((time.time() - t) / folds, 3)}
    for k, name in (("acc", "accuracy"), ("f1", "f1"), ("auc", "roc_auc")):
        v = r[f"test_{k}"]
        out[f"{name}_mean"], out[f"{name}_std"] = float(np.mean(v)), float(np.std(v))
    return out

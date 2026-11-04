"""TrustPipeline: loads saved artifacts and returns the full RiceTrust decision for new samples."""
import joblib
import numpy as np
import pandas as pd

from . import config as C
from . import reliability as R

# Plausible physical ranges are learned from training data (min/max with margin) for input validation.
class InputError(ValueError):
    pass


class TrustPipeline:
    def __init__(self, models_dir=None):
        d = models_dir or C.MODELS_DIR
        self.model = joblib.load(d / "best_model.joblib")
        self.cal = joblib.load(d / "calibrator.joblib")["cal"]
        self.conformal = joblib.load(d / "conformal.joblib")
        self.ood = joblib.load(d / "ood.joblib")
        self.labels = (C.CLASS_NAMES[0], C.CLASS_NAMES[1])

    @staticmethod
    def validate(X: pd.DataFrame) -> pd.DataFrame:
        if len(X) == 0:
            raise InputError("The file has no data rows. Add at least one grain.")
        missing = [c for c in C.FEATURE_COLS if c not in X.columns]
        if missing:
            raise InputError(f"Missing columns: {missing}")
        X = X[C.FEATURE_COLS].apply(pd.to_numeric, errors="coerce")
        if X.isna().any().any():
            raise InputError("Non-numeric or empty values found in feature columns")
        if (X["Area"] <= 0).any():
            raise InputError("Area must be positive")
        return X

    def predict(self, X: pd.DataFrame) -> pd.DataFrame:
        X = self.validate(X)
        p_raw = self.model.predict_proba(X)[:, 1]
        p1 = self.cal.predict(p_raw)
        sets = self.conformal.predict_sets(p1)
        ood_score = self.ood.score(X)
        ood_flag = ood_score > self.ood.threshold_
        decision = R.decide(p1, sets, ood_flag, self.labels)
        return pd.DataFrame({
            "decision": decision,
            "p_jasmine": p1, "p_gonen": 1 - p1,
            "confidence": np.maximum(p1, 1 - p1),
            "conformal_set": [", ".join(self.labels[i] for i in range(2) if s[i]) or "{}" for s in sets],
            "ood_score": ood_score, "ood_flag": ood_flag,
        }, index=X.index)

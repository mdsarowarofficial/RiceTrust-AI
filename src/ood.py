"""Isolation-Forest OOD detector. Threshold = 99th percentile of Val-B (in-distribution) scores."""
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from . import config as C


class OODDetector:
    def __init__(self, percentile=99.0, n_estimators=300):
        self.percentile = percentile
        self.pipe = Pipeline([("sc", StandardScaler()),
                              ("if", IsolationForest(n_estimators=n_estimators, random_state=C.SEED))])

    def fit(self, X_train):
        self.pipe.fit(X_train)
        return self

    def score(self, X):
        """Higher = more abnormal."""
        return -self.pipe.score_samples(X)

    def set_threshold(self, X_val_b):
        self.threshold_ = float(np.percentile(self.score(X_val_b), self.percentile))
        return self

    def is_ood(self, X):
        return self.score(X) > self.threshold_

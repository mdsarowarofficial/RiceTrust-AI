"""Calibration (Platt / isotonic), split-conformal prediction, and the final decision rule."""
import numpy as np
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression


# ---------- calibration metrics ----------
def brier(y, p):
    return float(np.mean((np.asarray(p) - np.asarray(y)) ** 2))


def ece(y, p, n_bins=10):
    """Expected calibration error for the positive-class probability."""
    y, p = np.asarray(y), np.asarray(p)
    bins = np.linspace(0, 1, n_bins + 1)
    idx = np.clip(np.digitize(p, bins) - 1, 0, n_bins - 1)
    e = 0.0
    for b in range(n_bins):
        m = idx == b
        if m.any():
            e += m.mean() * abs(y[m].mean() - p[m].mean())
    return float(e)


def reliability_points(y, p, n_bins=10):
    y, p = np.asarray(y), np.asarray(p)
    bins = np.linspace(0, 1, n_bins + 1)
    idx = np.clip(np.digitize(p, bins) - 1, 0, n_bins - 1)
    xs, ys, ns = [], [], []
    for b in range(n_bins):
        m = idx == b
        if m.any():
            xs.append(p[m].mean()); ys.append(y[m].mean()); ns.append(int(m.sum()))
    return np.array(xs), np.array(ys), np.array(ns)


# ---------- calibrators (fit on Val-A) ----------
def _logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p)).reshape(-1, 1)


class Calibrator:
    """method: 'platt' or 'isotonic'. Maps raw P(class=1) -> calibrated P(class=1)."""

    def __init__(self, method="platt"):
        self.method = method

    def fit(self, p_raw, y):
        if self.method == "platt":
            self.m_ = LogisticRegression(C=1e6, max_iter=1000).fit(_logit(p_raw), y)
        else:
            self.m_ = IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(p_raw, y)
        return self

    def predict(self, p_raw):
        p_raw = np.asarray(p_raw)
        if self.method == "platt":
            return self.m_.predict_proba(_logit(p_raw))[:, 1]
        return self.m_.predict(p_raw)


# ---------- split conformal (fit on Val-B) ----------
class SplitConformal:
    """Nonconformity score = 1 - P(true class). Prediction set = classes with score <= qhat."""

    def __init__(self, alpha=0.05):
        self.alpha = alpha

    def fit(self, p1, y):
        p1, y = np.asarray(p1), np.asarray(y)
        scores = 1 - np.where(y == 1, p1, 1 - p1)
        n = len(scores)
        level = min(1.0, np.ceil((n + 1) * (1 - self.alpha)) / n)
        self.qhat_ = float(np.quantile(scores, level, method="higher"))
        return self

    def predict_sets(self, p1):
        p1 = np.asarray(p1)
        in0 = p1 <= self.qhat_          # class 0 score = 1 - P(0) = p1
        in1 = (1 - p1) <= self.qhat_    # class 1 score = 1 - P(1)
        return np.stack([in0, in1], axis=1)  # boolean (n, 2)

    def coverage(self, p1, y):
        s = self.predict_sets(p1)
        return float(s[np.arange(len(y)), np.asarray(y).astype(int)].mean())


def set_sizes(sets):
    return sets.sum(axis=1)


# ---------- final decision rule (Section 4 of the guide) ----------
def decide(p1_cal, conf_sets, ood_flags, labels=("Gonen", "Jasmine")):
    """Order: OOD -> Unknown; empty set -> Unknown; both classes -> Needs Inspection; single -> label.
    labels[0] is class 0, labels[1] is class 1. VERIFY the mapping of 0/1 to variety before presenting."""
    out = []
    for p, s, o in zip(p1_cal, conf_sets, ood_flags):
        if o:
            out.append("Unknown")
        elif s.sum() == 0:
            out.append("Unknown")
        elif s.sum() == 2:
            out.append("Needs Inspection")
        else:
            out.append(labels[1] if s[1] else labels[0])
    return np.array(out)

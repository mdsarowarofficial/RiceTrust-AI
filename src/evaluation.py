"""Metrics and plots shared across notebooks."""
import numpy as np
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score


def basic_metrics(y, pred, p1):
    return {"accuracy": float(accuracy_score(y, pred)), "f1": float(f1_score(y, pred)), "roc_auc": float(roc_auc_score(y, p1))}


def selective_curve(y, p1, thresholds=None):
    """Reject the least-confident samples. Returns (coverage, error_on_accepted) arrays."""
    y, p1 = np.asarray(y), np.asarray(p1)
    conf = np.maximum(p1, 1 - p1)
    pred = (p1 >= 0.5).astype(int)
    if thresholds is None:
        thresholds = np.linspace(0.5, 0.999, 60)
    cov, err = [], []
    for t in thresholds:
        m = conf >= t
        if m.sum() == 0:
            continue
        cov.append(m.mean()); err.append((pred[m] != y[m]).mean())
    return np.array(cov), np.array(err)


def ood_auroc(score_in, score_out):
    y = np.r_[np.zeros(len(score_in)), np.ones(len(score_out))]
    return float(roc_auc_score(y, np.r_[score_in, score_out]))

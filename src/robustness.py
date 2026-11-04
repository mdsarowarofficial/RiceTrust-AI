"""Controlled perturbations: Gaussian measurement noise and physically-realistic camera-scale change."""
import numpy as np

from . import config as C

LENGTH_FEATS = ["MajorAxisLength", "MinorAxisLength", "EquivDiameter", "Perimeter"]
AREA_FEATS = ["Area", "ConvexArea"]
RATIO_FEATS = ["Eccentricity", "Extent", "Roundness", "AspectRation"]  # scale-free, unchanged by camera distance


def gaussian_noise(X, pct, seed=C.SEED):
    """Multiply every feature by (1 + N(0, pct/100))."""
    rng = np.random.default_rng(seed)
    return X * (1 + rng.normal(0, pct / 100.0, size=X.shape))


def camera_scale(X, s):
    """Lengths * s, areas * s^2, ratios unchanged."""
    Xs = X.copy()
    Xs[LENGTH_FEATS] = Xs[LENGTH_FEATS] * s
    Xs[AREA_FEATS] = Xs[AREA_FEATS] * (s ** 2)
    return Xs


def flip_rate(model, X, X_pert):
    return float((model.predict(X) != model.predict(X_pert)).mean())

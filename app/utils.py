import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import streamlit as st

from src import config as C
from src.pipeline import TrustPipeline

COLORS = {"Jasmine": "#2e7d32", "Gonen": "#1565c0", "Needs Inspection": "#ef6c00", "Unknown": "#c62828"}


@st.cache_resource
def get_pipeline():
    return TrustPipeline()


@st.cache_data
def get_val_b():
    return pd.read_csv(C.DATA_PROCESSED / "val_b.csv")


@st.cache_data
def demo_samples():
    """Demo rows taken from validation data (Val-B), never the test set."""
    tp = get_pipeline()
    vb = get_val_b()
    out = tp.predict(vb[C.FEATURE_COLS])
    cls = vb[C.TARGET_COL].values
    ok = out.decision.isin(["Jasmine", "Gonen"]).values
    jas = np.where((cls == 1) & ok & (out.decision.values == "Jasmine"))[0][0]
    gon = np.where((cls == 0) & ok & (out.decision.values == "Gonen"))[0][0]
    border = int(np.argmin(out.confidence.values))
    odd = vb[C.FEATURE_COLS].iloc[[jas]] * 1.5  # synthetic out-of-range grain (NOT a real other variety)
    d2 = pd.read_csv(C.DATA_EXTERNAL / "d2_features.csv")
    bas = d2[d2.Variety == "Basmati"][C.FEATURE_COLS].reset_index(drop=True)
    sf = get_scale_free()
    flagged = np.where(sf["ood"].score(bas[sf["features"]]) > sf["ood"].threshold_)[0]
    bas_row = bas.iloc[[int(flagged[0]) if len(flagged) else 0]]
    return {
        "Real Basmati (D2 image, unseen variety)": bas_row,
        "Normal Jasmine": vb[C.FEATURE_COLS].iloc[[jas]],
        "Normal Gonen": vb[C.FEATURE_COLS].iloc[[gon]],
        "Borderline (least confident in Val-B)": vb[C.FEATURE_COLS].iloc[[border]],
        "Out-of-range grain (synthetic, x1.5)": odd,
    }


@st.cache_resource
def get_scale_free():
    import joblib
    return joblib.load(C.MODELS_DIR / "scale_free.joblib")


def scale_free_flag(row):
    """Shape-only OOD check (scale-free features). Returns (score, flagged)."""
    sf = get_scale_free()
    s = float(sf["ood"].score(row[sf["features"]])[0])
    return s, s > sf["ood"].threshold_


def badge(decision: str) -> str:
    c = COLORS.get(decision, "#555")
    return f"<div style='padding:14px 18px;border-radius:10px;background:{c};color:white;font-size:28px;font-weight:700;display:inline-block'>{decision}</div>"

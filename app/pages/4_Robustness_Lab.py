import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import streamlit as st
from utils import C, get_pipeline, get_val_b
from src import robustness as RB

st.set_page_config(page_title="Robustness Lab", layout="wide")
st.title("Robustness Lab")
st.caption("Perturbs validation data (not the test set). Camera scale: lengths ×s, areas ×s², ratios unchanged.")
tp = get_pipeline()
vb = get_val_b(); X, y = vb[C.FEATURE_COLS], vb[C.TARGET_COL].values

c1, c2 = st.columns(2)
noise = c1.slider("Gaussian noise (%)", 0.0, 15.0, 0.0, 0.5)
scale = c2.slider("Camera scale factor", 0.85, 1.15, 1.00, 0.01)
Xp = RB.camera_scale(X, scale)
if noise > 0:
    Xp = RB.gaussian_noise(Xp, noise)

pred, pred0 = tp.model.predict(Xp), tp.model.predict(X)
out = tp.predict(Xp)
m1, m2, m3, m4 = st.columns(4)
m1.metric("Accuracy (forced)", f"{(pred == y).mean():.3f}")
m2.metric("Flip rate", f"{(pred != pred0).mean():.3f}")
m3.metric("Flagged Unknown", f"{(out.decision == 'Unknown').mean():.3f}")
m4.metric("Needs Inspection", f"{(out.decision == 'Needs Inspection').mean():.3f}")
st.bar_chart(out.decision.value_counts())

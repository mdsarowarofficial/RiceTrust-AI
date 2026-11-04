import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import plotly.graph_objects as go
import streamlit as st
import ui
from utils import C, get_pipeline, get_val_b
from src import robustness as RB

ui.setup("Robustness Lab", "flask", "Shake the measurements and watch the model react (validation data, never the test set)")
tp = get_pipeline()
vb = get_val_b()
X, y = vb[C.FEATURE_COLS], vb[C.TARGET_COL].values


@st.cache_data
def scale_curve():
    s = np.round(np.arange(0.85, 1.151, 0.025), 3)
    return s, [float((tp.model.predict(RB.camera_scale(X, v)) == y).mean()) for v in s]


c1, c2 = st.columns(2)
noise = c1.slider("Gaussian measurement noise (%)", 0.0, 15.0, 0.0, 0.5)
scale = c2.slider("Camera scale factor (1.00 = same distance)", 0.85, 1.15, 1.00, 0.01)
Xp = RB.camera_scale(X, scale)
if noise > 0:
    Xp = RB.gaussian_noise(Xp, noise)
pred, pred0 = tp.model.predict(Xp), tp.model.predict(X)
out = tp.predict(Xp)
acc = float((pred == y).mean())
m = st.columns(4)
m[0].markdown(ui.stat(f"{acc:.3f}", "Accuracy, forced answer", ui.GREEN if acc > .95 else "#f87171"), unsafe_allow_html=True)
m[1].markdown(ui.stat(f"{(pred != pred0).mean():.3f}", "Flip rate", "#fbbf24"), unsafe_allow_html=True)
m[2].markdown(ui.stat(f"{(out.decision == 'Unknown').mean():.3f}", "Flagged Unknown", "#f87171"), unsafe_allow_html=True)
m[3].markdown(ui.stat(f"{(out.decision == 'Needs Inspection').mean():.3f}", "Needs Inspection", "#fbbf24"), unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)

a, b = st.columns(2)
with a:
    s, accs = scale_curve()
    fig = go.Figure()
    fig.add_scatter(x=s, y=accs, mode="lines+markers", name="accuracy vs scale", line=dict(color=ui.GREEN, width=3))
    fig.add_scatter(x=[scale], y=[acc], mode="markers", name="you are here (incl. noise)",
                    marker=dict(size=16, color="#fbbf24", symbol="diamond", line=dict(color="#fff", width=2)))
    fig.update_layout(title="Accuracy as the camera moves", xaxis_title="scale", yaxis=dict(range=[0.7, 1.0]))
    st.plotly_chart(ui.style_fig(fig, 350), width="stretch")
with b:
    counts = out.decision.value_counts()
    fig = go.Figure(go.Bar(x=list(counts.index), y=list(counts.values), marker_color=[ui.PALETTE[k] for k in counts.index]))
    fig.update_layout(title="What the system answers now (validation grains)")
    st.plotly_chart(ui.style_fig(fig, 350), width="stretch")
if scale != 1.0 and (out.decision == "Unknown").mean() < 0.05 and acc < 0.95:
    ui.notice("Accuracy dropped but the system hardly says Unknown: <b>it is not protected against a camera-distance shift</b>. "
              "This is a known limitation (Results, RQ6).", "red")
else:
    ui.notice("Camera scale: lengths x s, areas x s squared, ratios unchanged. Try 1.10 to see the weakness.")
ui.footer()

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import ui
from utils import C, get_pipeline, get_val_b, demo_samples, scale_free_flag
from src import explain as X

ui.setup("Predict one grain", "scan", "Enter measurements or load a demo grain, then read the decision, the confidence and the reasons")
tp = get_pipeline()
vb = get_val_b()

with st.sidebar:
    st.markdown("<div class='eyebrow' style='margin:6px 0 8px 4px'>Demo grains</div>", unsafe_allow_html=True)
    for name, row in demo_samples().items():
        if st.button(name, width="stretch"):
            for f in C.FEATURE_COLS:
                st.session_state[f"in_{f}"] = float(row[f].iloc[0])

with st.expander("Grain measurements (10 features)", expanded=True):
    cols = st.columns(5)
    vals = {}
    for i, f in enumerate(C.FEATURE_COLS):
        vals[f] = cols[i % 5].number_input(f, value=st.session_state.get(f"in_{f}", float(vb[f].median())),
                                           format="%.4f", key=f"in_{f}")
row = pd.DataFrame([vals])
try:
    res = tp.predict(row).iloc[0]
except Exception as e:
    st.error(str(e)); st.stop()
sf_score, sf_flag = scale_free_flag(row)

reason = {"Jasmine": "Confident answer: one class in the conformal set and the grain looks familiar.",
          "Gonen": "Confident answer: one class in the conformal set and the grain looks familiar.",
          "Needs Inspection": "Both classes are plausible. A person should check this grain.",
          "Unknown": "The grain looks unlike the training data, or no class fits. No guess is made."}[res.decision]
left, right = st.columns([1.15, 1])
with left:
    st.markdown(f"<div class='verdict' style='--c:{ui.PALETTE[res.decision]}'><div class='eyebrow'>Decision</div>"
                f"<div class='big'><span class='ring'>{ui.icon(ui.STATUS_ICON[res.decision], 26, '#0a100d', 2.4)}</span>{res.decision}</div>"
                f"<div class='sub'>{reason}</div></div>", unsafe_allow_html=True)
    chips = ui.chip(f"Conformal set: {res.conformal_set}", "info")
    chips += ui.chip("Looks like training data" if not res.ood_flag else "Flagged by OOD check", "ok" if not res.ood_flag else "bad")
    chips += ui.chip("Shape check: familiar" if not sf_flag else "Shape check: unfamiliar shape", "ok" if not sf_flag else "warn")
    st.markdown(chips, unsafe_allow_html=True)
    if sf_flag:
        ui.notice(f"The scale-free shape check (score {sf_score:.3f}) says this grain's <b>shape</b> is unlike the D1 grains. "
                  "It may be a variety the model has never seen, so treat the label with caution.", "amber")
with right:
    st.plotly_chart(ui.gauge(float(res.p_jasmine)), width="stretch")

t1, t2, t3 = st.tabs(["Why this decision", "Grain profile", "Reliability numbers"])
with t1:
    @st.cache_resource
    def explainer():
        tr = pd.read_csv(C.DATA_PROCESSED / "train.csv")[C.FEATURE_COLS]
        return X.make_explainer(tp.model, tr, 300)

    exp, tf = explainer()
    sv = X.shap_values(exp, tf, row[C.FEATURE_COLS])
    st.plotly_chart(ui.shap_bars(list(sv.feature_names), [float(v) for v in sv.values[0]], [float(v) for v in sv.data[0]]), width="stretch")
    st.caption("SHAP shows what the model used, not causation. Green pushes toward Jasmine, blue toward Gonen.")
with t2:
    tr = pd.read_csv(C.DATA_PROCESSED / "train.csv")
    med = tr[C.FEATURE_COLS].median()
    fig = go.Figure()
    for cls, name in [(1, "Jasmine"), (0, "Gonen")]:
        m = tr[tr[C.TARGET_COL] == cls][C.FEATURE_COLS].median() / med
        fig.add_trace(go.Scatterpolar(r=list(m) + [m.iloc[0]], theta=C.FEATURE_COLS + [C.FEATURE_COLS[0]], name=f"{name} median",
                                      line=dict(color=ui.PALETTE[name], width=2), opacity=.85))
    g = row.iloc[0] / med
    fig.add_trace(go.Scatterpolar(r=list(g) + [g.iloc[0]], theta=C.FEATURE_COLS + [C.FEATURE_COLS[0]], name="This grain",
                                  line=dict(color="#f4faf6", width=3, dash="dot"), fill="toself", fillcolor="rgba(255,255,255,.07)"))
    fig.update_layout(title="Each feature relative to the overall median (1.0)",
                      polar=dict(bgcolor="rgba(0,0,0,0)", radialaxis=dict(range=[0.7, 1.35], showticklabels=False, gridcolor="rgba(255,255,255,.1)"),
                                 angularaxis=dict(gridcolor="rgba(255,255,255,.1)")))
    st.plotly_chart(ui.style_fig(fig, 450), width="stretch")
with t3:
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("P(Jasmine)", f"{res.p_jasmine:.3f}")
    m2.metric("Confidence", f"{res.confidence:.3f}")
    m3.metric("OOD score", f"{res.ood_score:.3f}", delta=f"threshold {tp.ood.threshold_:.3f}", delta_color="off")
    m4.metric("Shape-check score", f"{sf_score:.3f}")
ui.footer()

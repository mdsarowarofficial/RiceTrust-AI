import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import ui
from utils import C

ui.setup("Experiment results", "chart", "Every number on this page is read from reports/results/")
R, F = C.RESULTS_DIR, C.FIG_DIR
rd = lambda n: pd.read_csv(R / n)
BLUE, AMBER, RED, LIME = "#60a5fa", "#fbbf24", "#f87171", ui.LIME


def img(name, cap):
    if (F / name).exists():
        st.image(str(F / name), caption=cap)


tabs = st.tabs(["RQ1 Models", "RQ2 Calibration", "RQ3 Conformal", "RQ4 Unseen varieties", "RQ5 SHAP", "RQ6 Robustness", "RQ7 Features", "Final test"])

with tabs[0]:
    d = rd("model_comparison.csv").sort_values("accuracy_mean")
    fig = go.Figure(go.Bar(y=d.model, x=d.accuracy_mean, orientation="h", error_x=dict(type="data", array=d.accuracy_std, color="#9db3a3"),
                           marker=dict(color=d.accuracy_mean, colorscale=[[0, "#14532d"], [1, ui.GREEN]]),
                           text=[f"{v:.4f}" for v in d.accuracy_mean], textposition="inside", insidetextanchor="start", textfont=dict(color="white")))
    fig.update_layout(title="5-fold CV accuracy (error bars: 1 std)", xaxis=dict(range=[0.98, 0.992]))
    st.plotly_chart(ui.style_fig(fig, 370), width="stretch")
    ui.notice("All six models are within one standard deviation of each other: <b>no model is clearly better</b>. XGBoost is kept for its ROC-AUC and speed.")
    st.dataframe(d.sort_values("accuracy_mean", ascending=False), width="stretch")

with tabs[1]:
    d = rd("calibration_valB.csv")
    c1, c2 = st.columns(2)
    for col, m, t in [(c1, "brier", "Brier score (lower is better)"), (c2, "ece", "Expected calibration error (lower is better)")]:
        fig = px.bar(d, x="method", y=m, color="method", title=t, color_discrete_sequence=["#64748b", ui.GREEN, BLUE])
        fig.update_layout(showlegend=False, xaxis_title=None)
        col.plotly_chart(ui.style_fig(fig, 320), width="stretch")
    ui.notice("The raw model was already well calibrated, so Platt scaling gives only a small gain.")
    img("reliability_diagram.png", "Reliability diagram")

with tabs[2]:
    d = rd("conformal_valB.csv")
    fig = go.Figure()
    fig.add_bar(x=d.alpha.astype(str), y=d.target_coverage, name="target", marker_color="#64748b")
    fig.add_bar(x=d.alpha.astype(str), y=d.mean_coverage, name="mean coverage", marker_color=ui.GREEN)
    fig.add_bar(x=d.alpha.astype(str), y=d.min_coverage, name="worst single split", marker_color=AMBER)
    fig.update_layout(barmode="group", title="Coverage over 200 random splits", yaxis=dict(range=[0.8, 1.0]), xaxis_title="alpha")
    st.plotly_chart(ui.style_fig(fig, 350), width="stretch")
    ui.notice("The guarantee holds <b>on average</b>; one split can miss by 3-4 points. At alpha 0.05 and 0.10 the sets are empty, never both classes, so alpha = 0.01 was chosen.")
    st.dataframe(d, width="stretch")
    img("coverage_error_curve.png", "Selective prediction: reject the least confident samples")

with tabs[3]:
    ui.notice("<b>Honest result:</b> the deployed 10-feature system does <b>not</b> reliably say Unknown for real unseen varieties.", "red")
    d = rd("cross_dataset_full_model.csv").set_index("Variety")
    fig = go.Figure()
    for k in ["Gonen", "Jasmine", "Needs Inspection", "Unknown"]:
        fig.add_bar(y=d.index, x=d[k] * 100, name=k, orientation="h", marker_color=ui.PALETTE[k])
    fig.update_layout(barmode="stack", title="What the full system answers for each variety (% of grains)", xaxis_title="%")
    st.plotly_chart(ui.style_fig(fig, 370), width="stretch")
    s = rd("cross_dataset_scale_free.csv")
    fig2 = go.Figure(go.Bar(x=s.Variety, y=s.OOD_flag_rate * 100, marker_color=[RED if v > .5 else "#475569" for v in s.OOD_flag_rate],
                            text=[f"{v*100:.1f}%" for v in s.OOD_flag_rate], textposition="outside"))
    fig2.update_layout(title="Scale-free shape check: share of grains flagged as unfamiliar", yaxis=dict(range=[0, 115]))
    st.plotly_chart(ui.style_fig(fig2, 340), width="stretch")
    st.caption("Shape alone flags Basmati and Karacadag, but not Arborio or Ipsala (their shapes resemble Gonen). D2 Jasmine is a known class measured by a different source.")
    st.dataframe(d, width="stretch")
    img("cross_dataset_ood.png", "OOD scores on D2 varieties")

with tabs[4]:
    d = rd("shap_importance.csv").rename(columns={"Unnamed: 0": "feature"}).sort_values("mean_abs_shap")
    fig = go.Figure(go.Bar(y=d.feature, x=d.mean_abs_shap, orientation="h",
                           marker=dict(color=d.mean_abs_shap, colorscale=[[0, "#14532d"], [1, ui.LIME]])))
    fig.update_layout(title="Mean |SHAP| per feature")
    st.plotly_chart(ui.style_fig(fig, 390), width="stretch")
    st.caption("EquivDiameter and AspectRation get 0: they are redundant for XGBoost, not unimportant in general.")
    c1, c2 = st.columns(2)
    with c1: img("shap_beeswarm.png", "Global view")
    with c2: img("shap_waterfall_wrong.png", "A wrong prediction")

with tabs[5]:
    d = rd("robustness_valB.csv")
    c1, c2 = st.columns(2)
    for col, test, title in [(c1, "gaussian", "Measurement noise (%)"), (c2, "camera_scale", "Camera scale factor")]:
        x = d[d.test == test]
        fig = go.Figure()
        fig.add_scatter(x=x.level, y=x.accuracy, mode="lines+markers", name="accuracy", line=dict(color=ui.GREEN, width=3))
        fig.add_scatter(x=x.level, y=x.flip_rate, mode="lines+markers", name="flip rate", line=dict(color=RED, width=3))
        fig.update_layout(title=title)
        col.plotly_chart(ui.style_fig(fig, 350), width="stretch")
    ui.notice("Noise is tolerated up to about 2%. <b>Camera scale is the real weakness</b>: x1.1 drops accuracy to 0.85.", "amber")

with tabs[6]:
    d = rd("feature_subsets.csv")
    fig = go.Figure()
    fig.add_scatter(x=d.n_features, y=d.LR_acc, mode="lines+markers", name="Logistic Regression", line=dict(color=BLUE, width=3))
    fig.add_scatter(x=d.n_features, y=d.XGBoost_acc, mode="lines+markers", name="XGBoost", line=dict(color=ui.GREEN, width=3))
    fig.update_layout(title="CV accuracy vs number of features (added in SHAP order)", xaxis_title="features", yaxis=dict(range=[0.98, 0.99]))
    st.plotly_chart(ui.style_fig(fig, 350), width="stretch")
    st.dataframe(d, width="stretch")

with tabs[7]:
    ft = json.loads((R / "final_test_results.json").read_text())
    dr = ft["decision_rule"]
    c = st.columns(4)
    c[0].markdown(ui.stat(f"{ft['model_raw']['accuracy']*100:.2f}%", "accuracy"), unsafe_allow_html=True)
    c[1].markdown(ui.stat(f"{ft['model_raw']['f1']:.4f}", "F1", LIME), unsafe_allow_html=True)
    c[2].markdown(ui.stat(f"{ft['model_raw']['roc_auc']:.4f}", "ROC-AUC", BLUE), unsafe_allow_html=True)
    c[3].markdown(ui.stat(f"{dr['accuracy_on_answered']*100:.2f}%", f"accuracy on {dr['answered_fraction']*100:.1f}% answered", AMBER), unsafe_allow_html=True)
    st.caption("The test set was evaluated exactly once (notebook 12).")
    st.dataframe(pd.DataFrame(ft["robustness"]), width="stretch")
ui.footer()

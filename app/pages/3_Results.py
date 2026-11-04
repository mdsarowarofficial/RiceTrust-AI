import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import json
import pandas as pd
import streamlit as st
from utils import C

st.set_page_config(page_title="Results", layout="wide")
st.title("Experiment results")
R, F = C.RESULTS_DIR, C.FIG_DIR


def table(name, title):
    p = R / name
    if p.exists():
        st.subheader(title); st.dataframe(pd.read_csv(p), width="stretch")


def fig(name, cap):
    if (F / name).exists():
        st.image(str(F / name), caption=cap)


table("model_comparison.csv", "Model comparison (5-fold CV on train, mean ± std)")
fig("model_comparison.png", "CV accuracy per model")
table("calibration_valB.csv", "Calibration on Val-B (lower is better)")
fig("reliability_diagram.png", "Reliability diagram")
table("conformal_valB.csv", "Conformal coverage on Val-B (mean over 200 random splits)")
fig("coverage_error_curve.png", "Selective prediction: reject the least confident samples")
table("ood_synthetic.csv", "OOD detection — SYNTHETIC perturbations only (not real unseen varieties)")
fig("ood_scores.png", "OOD score histogram")
table("cross_dataset_full_model.csv", "Real unseen varieties (D2): deployed 10-feature system, rows = true variety")
table("cross_dataset_scale_free.csv", "Real unseen varieties (D2): scale-free shape model")
fig("cross_dataset_ood.png", "OOD detection on D2 varieties")
fig("shap_beeswarm.png", "SHAP global importance")
table("feature_subsets.csv", "Minimal feature subsets")
p = R / "final_test_results.json"
if p.exists():
    st.subheader("Final test set (evaluated once)"); st.json(json.loads(p.read_text()))

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matplotlib.pyplot as plt
import pandas as pd
import shap
import streamlit as st
from utils import C, get_pipeline, get_val_b, demo_samples, badge, scale_free_flag
from src import explain as X

st.set_page_config(page_title="Predict", layout="wide")
st.title("Predict one grain")
tp = get_pipeline()
vb = get_val_b()

with st.sidebar:
    st.header("Load demo sample")
    for name, row in demo_samples().items():
        if st.button(name, width="stretch"):
            for f in C.FEATURE_COLS:
                st.session_state[f"in_{f}"] = float(row[f].iloc[0])

cols = st.columns(5)
vals = {}
for i, f in enumerate(C.FEATURE_COLS):
    default = float(vb[f].median())
    vals[f] = cols[i % 5].number_input(f, value=st.session_state.get(f"in_{f}", default), format="%.4f", key=f"in_{f}")

row = pd.DataFrame([vals])
try:
    res = tp.predict(row).iloc[0]
except Exception as e:
    st.error(str(e)); st.stop()

c1, c2, c3 = st.columns([1.2, 1, 1])
c1.markdown(badge(res.decision), unsafe_allow_html=True)
c1.caption(f"Conformal set: {res.conformal_set}")
c2.metric("P(Jasmine) calibrated", f"{res.p_jasmine:.3f}")
c2.progress(float(res.p_jasmine))
c3.metric("OOD score", f"{res.ood_score:.3f}", delta=f"threshold {tp.ood.threshold_:.3f}", delta_color="off")
c3.write("🚩 looks unlike training data" if res.ood_flag else "✅ looks like training data")

sf_score, sf_flag = scale_free_flag(row)
if sf_flag:
    st.warning(f"Shape check (scale-free features) flags this grain as unlike D1 training shapes (score {sf_score:.3f}). "
               "It may be a variety the model has never seen, so treat the label above with caution.")
else:
    st.caption(f"Shape check (scale-free features): looks like D1 shapes (score {sf_score:.3f}).")

st.subheader("Why? (SHAP — what the model used, not causation)")


@st.cache_resource
def explainer():
    tr = pd.read_csv(C.DATA_PROCESSED / "train.csv")[C.FEATURE_COLS]
    return X.make_explainer(tp.model, tr, 300)


exp, tf = explainer()
sv = X.shap_values(exp, tf, row[C.FEATURE_COLS])
shap.plots.waterfall(sv[0], show=False)
st.pyplot(plt.gcf(), clear_figure=True)
st.caption("SHAP is shown on the model's raw output scale (log-odds for tree/linear models) for the 'Jasmine' direction.")

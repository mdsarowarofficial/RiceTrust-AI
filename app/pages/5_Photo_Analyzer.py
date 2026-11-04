import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cv2
import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
import ui
from utils import C, get_pipeline, scale_free_flag, COLORS
from src.image_features import features_all_grains

ui.setup("Photo Analyzer", "📷", "Experimental: upload a photo of separated grains and get a decision for each one")
ui.notice("Use a plain, contrasting background and grains that do not touch. Measurements are in <b>pixels</b>, so results depend on "
          "camera distance (see Robustness Lab). Only Jasmine and Gonen are known classes; Unknown means unlike the training data, not adulterated.", "blue")
up = st.file_uploader("Grain photo", type=["jpg", "jpeg", "png"])
if up is None:
    st.stop()
img = cv2.imdecode(np.frombuffer(up.read(), np.uint8), cv2.IMREAD_COLOR)
if img is None:
    st.error("Could not read this image."); st.stop()
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
feats, cnts = features_all_grains(gray)
if feats.empty:
    st.warning("No grains found. Try a plain background with better contrast."); st.stop()
tp = get_pipeline()
res = tp.predict(feats)
sf = [scale_free_flag(feats.iloc[[i]])[1] for i in range(len(feats))]
res["shape_check_flag"] = sf

BGR = {"Jasmine": (50, 125, 46), "Gonen": (192, 101, 21), "Needs Inspection": (0, 108, 239), "Unknown": (40, 40, 198)}
vis = img.copy()
for c, d in zip(cnts, res.decision):
    cv2.drawContours(vis, [c], -1, BGR[d], 3)
counts = res.decision.value_counts()
c1, c2 = st.columns([2, 1])
c1.image(cv2.cvtColor(vis, cv2.COLOR_BGR2RGB), caption="Outline colour = decision", width="stretch")
with c2:
    st.markdown(ui.stat(len(res), "grains found"), unsafe_allow_html=True)
    fig = go.Figure(go.Pie(labels=list(counts.index), values=list(counts.values), hole=.6,
                           marker=dict(colors=[COLORS[k] for k in counts.index]), textinfo="label+percent"))
    fig.update_layout(showlegend=False)
    st.plotly_chart(ui.style_fig(fig, 280), width="stretch")
    st.markdown(ui.chip(f"Shape check flags {int(res.shape_check_flag.sum())} grain(s)", "warn" if res.shape_check_flag.any() else "ok"), unsafe_allow_html=True)
    if len(res) < 5:
        st.caption("Few grains: percentages are not reliable.")
out = pd.concat([feats.round(3), res[["decision", "p_jasmine", "conformal_set", "ood_flag", "shape_check_flag"]]], axis=1)
st.dataframe(out, width="stretch")
st.download_button("Download per-grain CSV", out.to_csv(index=False), "photo_grains.csv", "text/csv")

ui.footer()

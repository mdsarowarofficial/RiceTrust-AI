import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cv2
import numpy as np
import pandas as pd
import streamlit as st
import ui
from utils import get_pipeline, scale_free_flag
from src.image_features import features_all_grains

ui.setup("Photo Analyzer", "camera", "Experimental: upload a photo of separated grains and get a decision for each one")
ui.notice("Use a plain, contrasting background and grains that do not touch. Measurements are in <b>pixels</b>, so results depend on "
          "camera distance (see Robustness Lab). Only Jasmine and Gonen are known classes; Unknown means unlike the training data, not adulterated.")
up = st.file_uploader("Grain photo", type=["jpg", "jpeg", "png"])
if up is None:
    ui.footer(); st.stop()
img = cv2.imdecode(np.frombuffer(up.read(), np.uint8), cv2.IMREAD_COLOR)
if img is None:
    st.error("Could not read this image."); st.stop()
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
feats, cnts, merged = features_all_grains(gray)
if feats.empty:
    st.warning("No grains found. Try a plain background with better contrast."); st.stop()
n_merged = int(merged.sum())
if n_merged:
    ui.notice(f"{n_merged} blob(s) look like <b>two or more touching grains</b> and were skipped (grey outline). "
              "Separate the grains and retake the photo for a reliable count.", "amber")
feats, cnts_all = feats[~merged].reset_index(drop=True), cnts
cnts_ok = [c for c, m in zip(cnts, merged) if not m]
cnts_bad = [c for c, m in zip(cnts, merged) if m]
if feats.empty:
    st.warning("Every blob looks like touching grains. Separate the grains and try again."); st.stop()
tp = get_pipeline()
res = tp.predict(feats)
res["shape_check_flag"] = [scale_free_flag(feats.iloc[[i]])[1] for i in range(len(feats))]

BGR = {"Jasmine": (153, 211, 52), "Gonen": (250, 165, 96), "Needs Inspection": (36, 191, 251), "Unknown": (113, 113, 248)}
vis = img.copy()
for c, d in zip(cnts_ok, res.decision):
    cv2.drawContours(vis, [c], -1, BGR[d], 3)
cv2.drawContours(vis, cnts_bad, -1, (150, 150, 150), 3)
counts = res.decision.value_counts()
c1, c2 = st.columns([2, 1])
c1.image(cv2.cvtColor(vis, cv2.COLOR_BGR2RGB), caption="Outline colour = decision", width="stretch")
with c2:
    st.markdown(ui.stat(len(res), "grains found"), unsafe_allow_html=True)
    st.plotly_chart(ui.donut(list(counts.index), list(counts.values), 270, "decisions"), width="stretch")
    n_flag = int(res.shape_check_flag.sum())
    st.markdown(ui.chip(f"Shape check flags {n_flag} grain(s)", "warn" if n_flag else "ok"), unsafe_allow_html=True)
    if len(res) < 5:
        st.caption("Few grains: percentages are not reliable.")
out = pd.concat([feats.round(3), res[["decision", "p_jasmine", "conformal_set", "ood_flag", "shape_check_flag"]]], axis=1)
st.dataframe(out, width="stretch")
st.download_button("Download per-grain CSV", out.to_csv(index=False), "photo_grains.csv", "text/csv")
ui.footer()

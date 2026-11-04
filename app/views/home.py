import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import streamlit as st
import ui
from utils import C

ui.setup("RiceTrust AI", "home")
ft = json.loads((C.RESULTS_DIR / "final_test_results.json").read_text())
dr = ft["decision_rule"]

ui.hero("Rice variety verification",
        "Know the variety.<br>Know how sure.<br><em>Know when not to answer.</em>",
        "Ten grain measurements in. A decision out: with the reasons, an honest confidence, and the discipline to say "
        "<i>Needs Inspection</i> or <i>Unknown</i> instead of guessing.",
        ("Explainable", "Calibrated", "Conformal abstention", "Out-of-distribution check", "Stress-tested"))

c = st.columns(4)
c[0].markdown(ui.stat(f"{ft['model_raw']['accuracy']*100:.2f}%", "Test accuracy, forced answer"), unsafe_allow_html=True)
c[1].markdown(ui.stat(f"{dr['accuracy_on_answered']*100:.2f}%", f"Accuracy on the {dr['answered_fraction']*100:.1f}% it answers", ui.LIME), unsafe_allow_html=True)
c[2].markdown(ui.stat(f"{ft['conformal']['coverage']*100:.1f}%", "Conformal coverage, target 99%", "#60a5fa"), unsafe_allow_html=True)
c[3].markdown(ui.stat(f"{dr['counts']['Needs Inspection'] + dr['counts']['Unknown']}", "of 3,637 test grains held back", "#fbbf24"), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
st.markdown("#### How a decision is made")
st.markdown("""
<div class='flow'>
 <div class='step'><div class='n'>01</div><b>Measure</b><div>10 shape features of one grain</div></div>
 <div class='step'><div class='n'>02</div><b>Predict</b><div>XGBoost gives a raw probability</div></div>
 <div class='step'><div class='n'>03</div><b>Calibrate</b><div>Platt scaling makes it honest</div></div>
 <div class='step'><div class='n'>04</div><b>Conformal</b><div>Set of plausible classes, alpha 0.01</div></div>
 <div class='step'><div class='n'>05</div><b>OOD check</b><div>Isolation Forest: is it familiar?</div></div>
 <div class='step'><div class='n'>06</div><b>Decide</b><div>Label, Needs Inspection or Unknown</div></div>
</div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
st.markdown("#### Four possible answers")
a = st.columns(4)
texts = {"Jasmine": "Confident: one class in the conformal set and the grain looks familiar.",
         "Gonen": "Confident: one class in the conformal set and the grain looks familiar.",
         "Needs Inspection": "Both classes are still plausible. A person should look at this grain.",
         "Unknown": "Unlike the training data, or no class fits. No guess is made."}
for col, k in zip(a, texts):
    col.markdown(ui.outcome(k, texts[k]), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
left, right = st.columns([1.1, 1])
with left:
    st.markdown("#### What the 3,637 test grains became")
    labels = list(dr["counts"].keys())
    st.plotly_chart(ui.donut(labels, [dr["counts"][k] for k in labels], 340, "test set"), width="stretch")
with right:
    st.markdown("#### Read before you trust it")
    st.markdown(ui.card("Honest limits", """<ul>
<li>Two classes, one easy dataset: high accuracy is expected.</li>
<li>Real unseen varieties (Basmati, Ipsala) are <b>not</b> reliably called Unknown. See Results, RQ4.</li>
<li>A 10% camera-scale change drops accuracy to 85%.</li>
<li>No adulteration labels: this app cannot detect fake rice.</li></ul>""", "alert"), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
st.markdown("#### Explore")
n = st.columns(5)
for col, (ic, name, desc) in zip(n, [("scan", "Predict", "One grain, full explanation"), ("file", "Batch CSV", "Many grains at once"),
                                     ("chart", "Results", "All seven experiments"), ("flask", "Robustness Lab", "Break it with noise"),
                                     ("camera", "Photo Analyzer", "Upload a grain photo")]):
    col.markdown(ui.card(name, desc, ic), unsafe_allow_html=True)
ui.footer()

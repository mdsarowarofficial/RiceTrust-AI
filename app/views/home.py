import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import plotly.graph_objects as go
import streamlit as st
import ui
from utils import C

ui.setup("RiceTrust AI", "🌾", "Trustworthy rice variety verification")
ft = json.loads((C.RESULTS_DIR / "final_test_results.json").read_text())
dr = ft["decision_rule"]

ui.hero("Know the variety. Know how sure. Know when not to answer.",
        "Give RiceTrust AI ten grain measurements. It answers Jasmine or Gonen, explains why, "
        "reports an honest confidence, and refuses to guess when a grain looks unfamiliar.",
        ("Explainable (SHAP)", "Calibrated", "Conformal abstain", "OOD check", "Stress-tested"))

c = st.columns(4)
c[0].markdown(ui.stat(f"{ft['model_raw']['accuracy']*100:.2f}%", "Test accuracy (forced answer)"), unsafe_allow_html=True)
c[1].markdown(ui.stat(f"{dr['accuracy_on_answered']*100:.2f}%", f"Accuracy on the {dr['answered_fraction']*100:.1f}% it answers", "#7cb342"), unsafe_allow_html=True)
c[2].markdown(ui.stat(f"{ft['conformal']['coverage']*100:.1f}%", "Conformal coverage (target 99%)", "#1565c0"), unsafe_allow_html=True)
c[3].markdown(ui.stat(f"{dr['counts']['Needs Inspection'] + dr['counts']['Unknown']}", "of 3,637 test grains held back", "#ef6c00"), unsafe_allow_html=True)

st.markdown("### How a decision is made")
st.markdown("""
<div class='flow'>
 <div class='step'><div class='n'>1</div><b>Measure</b><div>10 shape features of one grain</div></div>
 <div class='step'><div class='n'>2</div><b>Predict</b><div>XGBoost gives a raw probability</div></div>
 <div class='step'><div class='n'>3</div><b>Calibrate</b><div>Platt scaling makes it honest</div></div>
 <div class='step'><div class='n'>4</div><b>Conformal</b><div>Set of plausible classes (α = 0.01)</div></div>
 <div class='step'><div class='n'>5</div><b>OOD check</b><div>Isolation Forest: is it familiar?</div></div>
 <div class='step'><div class='n'>6</div><b>Decide</b><div>Label, Needs Inspection or Unknown</div></div>
</div>""", unsafe_allow_html=True)

st.markdown("### Possible answers")
a = st.columns(4)
for col, (k, t) in zip(a, [("Jasmine", "Confident: the conformal set holds one class and the grain looks familiar."),
                           ("Gonen", "Confident: the conformal set holds one class and the grain looks familiar."),
                           ("Needs Inspection", "Both classes are still plausible. A person should look."),
                           ("Unknown", "Unlike the training data, or no class fits.")]):
    col.markdown(f"<div class='card' style='border-top:6px solid {ui.PALETTE[k]}'><h4>{ui.ICON[k]} {k}</h4><p>{t}</p></div>",
                 unsafe_allow_html=True)

left, right = st.columns([1.1, 1])
with left:
    st.markdown("### What the 3,637 test grains became")
    labels = list(dr["counts"].keys())
    fig = go.Figure(go.Pie(labels=labels, values=[dr["counts"][k] for k in labels], hole=.62, sort=False,
                           marker=dict(colors=[ui.PALETTE[k] for k in labels]), textinfo="label+percent"))
    fig.update_layout(showlegend=False, annotations=[dict(text="test<br>set", x=.5, y=.5, showarrow=False, font_size=18)])
    st.plotly_chart(ui.style_fig(fig, 330), width="stretch")
with right:
    st.markdown("### Honest limits")
    st.markdown(ui.card("Read before you trust it", """
<ul><li>Two classes, one easy dataset: high accuracy is expected.</li>
<li>Real unseen varieties (Basmati, Ipsala) are <b>not</b> reliably called Unknown. See Results.</li>
<li>A 10% camera-scale change drops accuracy to 85%.</li>
<li>No adulteration labels: this app cannot detect fake rice.</li></ul>"""), unsafe_allow_html=True)

st.markdown("### Explore")
n = st.columns(5)
for col, (icon, name, desc) in zip(n, [("🔬", "Predict", "One grain, full explanation"), ("📄", "Batch CSV", "Many grains at once"),
                                       ("📊", "Results", "All experiments"), ("🧪", "Robustness Lab", "Break it with noise"),
                                       ("📷", "Photo Analyzer", "Upload a grain photo")]):
    col.markdown(ui.card(f"{icon} {name}", desc), unsafe_allow_html=True)
ui.footer()

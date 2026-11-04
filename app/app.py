import streamlit as st
from utils import C

st.set_page_config(page_title="RiceTrust AI", page_icon="🌾", layout="wide")
st.title("🌾 RiceTrust AI")
st.subheader("Explainable, uncertainty-aware rice variety verification")

st.markdown(f"""
Give the app **10 grain measurements** and it answers **Jasmine** or **Gonen**, shows *why*,
reports a calibrated confidence, and **refuses to guess** when it is unsure or the grain looks unfamiliar.

| Output | Meaning |
|---|---|
| **Jasmine / Gonen** | Confident answer (conformal set has one class, grain looks like training data) |
| **Needs Inspection** | Model is confused: both classes remain plausible |
| **Unknown** | Grain looks unlike training data, or no class fits |

**Decision rule order:** OOD check → conformal set → label with calibrated probability + SHAP.
All thresholds were set on validation data, never on the test set. Conformal level: α = {C.CONFORMAL_ALPHA}.

**Pages:** Predict · Batch CSV · Results · Robustness Lab (use the sidebar).

**Limitations:** two classes only, one easy dataset, unknown measurement process, no adulteration labels
(this app **cannot** detect fake rice), "Unknown" means *different from training data*, not *fake*.
""")

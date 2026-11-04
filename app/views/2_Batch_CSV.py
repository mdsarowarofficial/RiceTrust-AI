import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import ui
from utils import C, get_pipeline, get_val_b

ui.setup("Batch CSV", "file", "Upload many grains and get a decision for every row")
tp = get_pipeline()
c1, c2 = st.columns([2.2, 1])
c1.markdown(ui.card("Required columns", ", ".join(f"<code>{f}</code>" for f in C.FEATURE_COLS) +
                    "<br>Extra columns such as <code>id</code> or <code>Class</code> are ignored.", "file"), unsafe_allow_html=True)
with c2:
    st.download_button("Download example CSV (50 rows)", get_val_b()[C.FEATURE_COLS].head(50).to_csv(index=False),
                       "example_input.csv", "text/csv", width="stretch")
st.markdown("<br>", unsafe_allow_html=True)
up = st.file_uploader("Drop your CSV here", type="csv")
if not up:
    ui.footer(); st.stop()
try:
    df = pd.read_csv(up)
    out = tp.predict(df)
except UnicodeDecodeError:
    st.error("This does not look like a text CSV file (it could not be decoded as UTF-8)."); st.stop()
except pd.errors.EmptyDataError:
    st.error("The file is empty."); st.stop()
except Exception as e:
    st.error(f"Could not process this file: {e}"); st.stop()
res = pd.concat([df.reset_index(drop=True), out.reset_index(drop=True)], axis=1)
counts = out.decision.value_counts()
cols = st.columns(5)
cols[0].markdown(ui.stat(len(out), "grains analysed"), unsafe_allow_html=True)
for col, k in zip(cols[1:], ["Jasmine", "Gonen", "Needs Inspection", "Unknown"]):
    col.markdown(ui.stat(int(counts.get(k, 0)), k, ui.PALETTE[k]), unsafe_allow_html=True)
st.markdown("<br>", unsafe_allow_html=True)
a, b = st.columns([1, 1.3])
with a:
    st.plotly_chart(ui.donut(list(counts.index), list(counts.values), 310, "decisions"), width="stretch")
with b:
    h = go.Figure(go.Histogram(x=out.p_jasmine, nbinsx=30, marker_color=ui.GREEN))
    h.update_layout(title="Distribution of calibrated P(Jasmine)", xaxis_title="probability", yaxis_title="grains")
    st.plotly_chart(ui.style_fig(h, 310), width="stretch")
st.dataframe(res, width="stretch", height=380)
st.download_button("Download results CSV", res.to_csv(index=False), "ricetrust_results.csv", "text/csv")
ui.footer()

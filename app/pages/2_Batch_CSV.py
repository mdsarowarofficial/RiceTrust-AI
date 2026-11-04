import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import streamlit as st
from utils import C, get_pipeline, get_val_b

st.set_page_config(page_title="Batch CSV", layout="wide")
st.title("Batch CSV prediction")
tp = get_pipeline()
st.write("Required columns:", ", ".join(C.FEATURE_COLS), "(extra columns such as `id`/`Class` are ignored)")
st.download_button("Download example CSV (50 validation rows)", get_val_b()[C.FEATURE_COLS].head(50).to_csv(index=False),
                   "example_input.csv", "text/csv")
up = st.file_uploader("Upload CSV", type="csv")
if up:
    try:
        df = pd.read_csv(up)
        out = tp.predict(df)
    except Exception as e:
        st.error(f"Could not process file: {e}"); st.stop()
    res = pd.concat([df.reset_index(drop=True), out.reset_index(drop=True)], axis=1)
    st.subheader("Summary")
    st.bar_chart(out.decision.value_counts())
    st.dataframe(res, width="stretch")
    st.download_button("Download results CSV", res.to_csv(index=False), "ricetrust_results.csv", "text/csv")

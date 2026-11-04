from pathlib import Path

import streamlit as st

pages = [
    st.Page("views/home.py", title="Home", icon=":material/home:", default=True),
    st.Page("views/1_Predict.py", title="Predict", icon=":material/biotech:"),
    st.Page("views/2_Batch_CSV.py", title="Batch CSV", icon=":material/table_view:"),
    st.Page("views/3_Results.py", title="Results", icon=":material/insights:"),
    st.Page("views/4_Robustness_Lab.py", title="Robustness Lab", icon=":material/science:"),
    st.Page("views/5_Photo_Analyzer.py", title="Photo Analyzer", icon=":material/photo_camera:"),
]
st.logo(str(Path(__file__).parent / "assets" / "logo.svg"), size="large")
st.navigation(pages).run()

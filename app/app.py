import streamlit as st

pages = [
    st.Page("views/home.py", title="Home", icon="🏠", default=True),
    st.Page("pages/1_Predict.py", title="Predict", icon="🔬"),
    st.Page("pages/2_Batch_CSV.py", title="Batch CSV", icon="📄"),
    st.Page("pages/3_Results.py", title="Results", icon="📊"),
    st.Page("pages/4_Robustness_Lab.py", title="Robustness Lab", icon="🧪"),
    st.Page("pages/5_Photo_Analyzer.py", title="Photo Analyzer", icon="📷"),
]
st.navigation(pages).run()

import streamlit as st
import pandas as pd
from io import BytesIO
from exception_requests.registry import log_exception_request

def exception_dashboard_ui(exception_cols):
    selected_exception = st.selectbox(
        "Select Exception Type",
        ["-- All Exceptions --"] + exception_cols + ["➕ New Exception Request"]
    )

    if selected_exception == "➕ New Exception Request":
        txt = st.text_area("Describe exception")
        if st.button("Submit Request"):
            if txt.strip():
                log_exception_request(txt.strip())
                st.success("Exception logged for developer review")
        st.stop()

    return selected_exception
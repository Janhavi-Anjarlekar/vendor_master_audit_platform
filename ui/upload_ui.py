# ui/upload_ui.py
import streamlit as st
import pandas as pd
from io import BytesIO
from ui.mapping_ui import column_mapping_ui

def upload_file_ui(uploaded_file):

    # 🔐 SAVE FILE BYTES (CRITICAL FOR STREAMLIT CLOUD)
    st.session_state["file_bytes"] = uploaded_file.getvalue()
    st.session_state["file_name"] = uploaded_file.name

    # ---------- HANDLE CSV ----------
    if uploaded_file.name.lower().endswith(".csv"):
        df = pd.read_csv(BytesIO(st.session_state["file_bytes"]))
        st.session_state.raw_df = df
        st.success("CSV file uploaded successfully")

    # ---------- HANDLE EXCEL ----------
    else:
        excel_file = pd.ExcelFile(BytesIO(st.session_state["file_bytes"]))
        sheet_names = excel_file.sheet_names

        selected_sheet = st.selectbox(
            "📄 Select Sheet to Audit",
            sheet_names
        )

        df = pd.read_excel(
            BytesIO(st.session_state["file_bytes"]),
            sheet_name=selected_sheet
        )

        st.session_state.raw_df = df
        st.success(f"Sheet '{selected_sheet}' loaded successfully")

    # ---------- PREVIEW ----------
    st.dataframe(st.session_state.raw_df.head())

    return df
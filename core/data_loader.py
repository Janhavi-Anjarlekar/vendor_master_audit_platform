import pandas as pd
from io import BytesIO
import streamlit as st

@st.cache_data(show_spinner="📥 Loading file...")
def load_file(file_bytes: bytes, filename: str, sheet: str | None):
    """
    Load CSV or Excel sheet.
    """
    if filename.lower().endswith(".csv"):
        return pd.read_csv(BytesIO(file_bytes))

    return pd.read_excel(
        BytesIO(file_bytes),
        sheet_name=sheet,
        engine="openpyxl"
    )


@st.cache_data(show_spinner=False)
def get_excel_sheets(file_bytes: bytes):
    """
    Return list of sheet names from Excel file.
    """
    xls = pd.ExcelFile(BytesIO(file_bytes), engine="openpyxl")
    return xls.sheet_names

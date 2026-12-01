import streamlit as st
from export.excel_exporter import (
    generate_single_workbook,
    generate_multiple_workbooks,
    generate_selected_exception
)

@st.cache_data(show_spinner="📦 Preparing Excel file...")
def prepare_single_export(audit_df, exception_map, selected, include_all):
    return generate_single_workbook(
        audit_df,
        exception_map,
        selected,
        include_all
    )

@st.cache_data(show_spinner="📦 Preparing ZIP file...")
def prepare_multi_export(exception_map, selected, file_base):
    return generate_multiple_workbooks(
        exception_map,
        selected,
        file_base
    )
@st.cache_data(show_spinner="📦 Preparing Excel file...")
def prepare_selected_export(dashboard_df):
    return generate_selected_exception(dashboard_df)
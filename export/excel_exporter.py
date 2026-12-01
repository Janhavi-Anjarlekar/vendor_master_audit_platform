import pandas as pd
from io import BytesIO
from zipfile import ZipFile
import streamlit as st

def generate_selected_exception(dashboard_df):
    buffer = BytesIO()

    with pd.ExcelWriter(buffer) as writer:
        dashboard_df.to_excel(
            writer,
            index=False,
            sheet_name="Exception_Report"
        )

    buffer.seek(0)
    return buffer

def generate_single_workbook(audit_df, exception_map, selected, include_all=True):
    buffer = BytesIO()

    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:

        if include_all:
            all_df = audit_df[audit_df[list(exception_map.keys())].any(axis=1)]
            if not all_df.empty:
                all_df.to_excel(writer, index=False, sheet_name="All_Exceptions")

        for exc in selected:
            df_exc = exception_map.get(exc)
            if df_exc is not None and not df_exc.empty:
                df_exc.to_excel(writer, index=False, sheet_name=exc[:31])

    return buffer.getvalue()


def generate_multiple_workbooks(exception_map, selected, file_base):
    zip_buffer = BytesIO()

    with ZipFile(zip_buffer, "w") as zip_file:

        for exc in selected:
            df_exc = exception_map.get(exc)
            if df_exc is None or df_exc.empty:
                continue

            excel_buffer = BytesIO()

            with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                df_exc.to_excel(writer, index=False, sheet_name=exc[:31])

            zip_file.writestr(
                f"{exc}_{file_base}.xlsx",
                excel_buffer.getvalue()
            )

    return zip_buffer.getvalue()

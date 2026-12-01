import streamlit as st

# ------------------------------------------------------------
# PAGE CONFIG (MUST BE FIRST STREAMLIT CALL)
# ------------------------------------------------------------
st.set_page_config(
    page_title="Dynamic Vendor Master Audit",
    layout="wide"
)

from ui.styles import load_global_styles
from ui.dashboard import dashboard_ui
from ui.multi_x_diff_y_ui import multi_x_diff_y_ui
from core.data_loader import load_file, get_excel_sheets
from services.audit_service import run_audit
from services.export_service import (
    prepare_single_export,
    prepare_multi_export,
    prepare_selected_export
)
from exception_requests.registry import (
    log_exception_request,
    get_pending_count
)
from exception_requests.request_page import request_page_ui

load_global_styles()
st.title("🧾 Dynamic Vendor Master Audit Tool")

# ------------------------------------------------------------
# Exception File
# ------------------------------------------------------------

pending_count = get_pending_count()

# ------------------------------------------------------------
# REQUEST BUTTON (TOP RIGHT)
# ------------------------------------------------------------
nav_l, nav_r = st.columns([2, 8])
with nav_l:
    if st.button(f"📝 Requests ({pending_count})"):
        st.session_state.page = "requests"
        st.rerun()

# ------------------------------------------------------------
# SESSION STATE INITIALIZATION
# ------------------------------------------------------------
def init_session_state():
    defaults = {
        "page": "main",
        "raw_df": None,
        "audit_df": None,
        "exception_cols": [],
        "mappings": [],
        "multi_x_diff_y_rules": [],
        "show_filename_input_1": False,
        "show_filename_input_2": False,
        "show_filename_input_3": False,
        "download_bytes": None,
        "download_zip": None,
        "download_type": None,  
        "file_bytes": None,
        "file_name": None,
        "selected_exception": None,
        "dashboard_df": None,
        "valid_exception_map": {},
        "selected_exceptions": [],
        "last_file_signature": None,
        "show_bulk_export": False,
        "show_dashboard_ui": False,
        "include_all": True,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_session_state()

def safe_display_df(df):
    """
    Make dataframe Arrow-safe for Streamlit display
    """
    df = df.copy()
    for col in df.columns:
        if df[col].dtype == "object":
            df[col] = df[col].astype(str)
    return df

# ------------------------------------------------------------
# FILE UPLOAD
# ------------------------------------------------------------
uploaded_file = st.file_uploader(
    "📤 Upload Vendor Master Excel",
    type=["xlsx", "xls", "csv"]
)

if uploaded_file:

    file_signature = (uploaded_file.name, uploaded_file.size)

    if st.session_state.last_file_signature != file_signature:
        st.session_state.last_file_signature = file_signature

        st.session_state.raw_df = None
        st.session_state.audit_df = None
        st.session_state.exception_cols = []
        st.session_state.dashboard_df = None
        st.session_state.valid_exception_map = {}
        st.session_state.selected_exception = None
        st.session_state.multi_x_diff_y_rules = []

    st.session_state.file_bytes = uploaded_file.getvalue()
    st.session_state.file_name = uploaded_file.name

    if uploaded_file.name.lower().endswith(".csv"):
        df = load_file(
            st.session_state.file_bytes,
            uploaded_file.name,
            None
        )
    else:
        sheet_names = get_excel_sheets(st.session_state.file_bytes)
        sheet = st.selectbox("📄 Select Sheet", sheet_names)

        df = load_file(
            st.session_state.file_bytes,
            uploaded_file.name,
            sheet
        )

    st.session_state.raw_df = df
    st.success("File loaded successfully")
    st.dataframe(
        safe_display_df(df.head()),
        width="stretch"
    )
    df = st.session_state.raw_df
    columns = df.columns.tolist()

    # ------------------------------------------------------------
    # COLUMN MAPPING
    # ------------------------------------------------------------
    if not st.session_state.mappings:
        st.session_state.mappings = [
            {"label": "", "column": None},
            {"label": "", "column": None},
            {"label": "", "column": None},
            {"label": "", "column": None},
        ]

    st.subheader("🛠️ Column Mapping")

    selected_cols = []
    remove_idx = None

    for i, m in enumerate(st.session_state.mappings):
        c1, c2, c3 = st.columns([3, 6, 1])

        with c1:
            m["label"] = st.text_input("Field Name", m["label"], key=f"lbl_{i}")

        with c2:
            options = ["-- Select Column --"] + [
                c for c in columns if c not in selected_cols or c == m["column"]
            ]
            sel = st.selectbox("Column", options, key=f"col_{i}")
            m["column"] = None if sel == "-- Select Column --" else sel
            if m["column"]:
                selected_cols.append(m["column"])

        with c3:
            if st.button("❌", key=f"rm_{i}"):
                remove_idx = i

    if remove_idx is not None:
        st.session_state.mappings.pop(remove_idx)
        st.session_state["_refresh"] = True
        st.rerun()

    if st.button("➕ Add Mapping"):
        st.session_state.mappings.append({"label": "", "column": None})
        st.session_state["_refresh"] = True
        st.rerun()

    # ------------------------------------------------------------
    # RUN AUDIT
    # ------------------------------------------------------------
    st.session_state.valid_mappings = {
            m["label"]: m["column"]
            for m in st.session_state.mappings
            if m["label"] and m["column"]
        }
    if st.button("🔍 Run Validation"):
        if len(st.session_state.valid_mappings)==0:
            st.error("❌ Please select at least one field and column before running validation.")
            st.stop()
        
        audit_df = run_audit(df.copy(),st.session_state.valid_mappings, st.session_state.multi_x_diff_y_rules)

        st.session_state.audit_df=audit_df
        st.session_state.exception_cols = [
            c for c in audit_df.columns if audit_df[c].dtype == bool
        ]
        st.success("✅ Audit completed")

    # ------------------------------------------------------------
    # DYNAMIC EXCEPTION SELECTION & DASHBOARD
    # ------------------------------------------------------------
    if st.session_state.audit_df is not None:
        
        audit_df = st.session_state.audit_df
        exception_cols = st.session_state.exception_cols
        valid_exceptions = [
            c for c in st.session_state.exception_cols if audit_df[c].any()
        ]

        if valid_exceptions:
            st.subheader("🎯 Dynamic Exception Selection")

            selected_exception = st.selectbox(
                "Select Exception Type",
                ["-- All Exceptions --"]  + exception_cols + ["➕ New Exception Request", "⚙️ Same Multiple X Different Multiple Y"]
            )
                    
            if selected_exception == "➕ New Exception Request":
                txt = st.text_area("Describe exception")
                if st.button("Submit Request"):
                    if txt.strip():
                        log_exception_request(txt.strip())
                        st.success("Exception logged for developer review")
                st.stop()
            if selected_exception == "⚙️ Same Multiple X Different Multiple Y":
                mapped_labels = list(st.session_state.valid_mappings.keys())
                multi_rule_config = multi_x_diff_y_ui(mapped_labels)

                if multi_rule_config:
                    existing_names = {
                        r["exception_name"]
                        for r in st.session_state.multi_x_diff_y_rules
                    }

                    if multi_rule_config["exception_name"] in existing_names:
                        st.warning("⚠️ This rule already exists.")
                    else:
                        st.session_state.multi_x_diff_y_rules.append(multi_rule_config)
                        st.success("Rule added. Click Run validation again.")
                st.stop()

            if selected_exception != st.session_state.selected_exception:
                # Build exception dataset
                if selected_exception == "-- All Exceptions --":
                        dashboard_df = audit_df[audit_df[valid_exceptions].any(axis=1)]
                        exception_map = {
                            exc: audit_df[audit_df[exc]]
                            for exc in valid_exceptions
                        }
                else:
                    dashboard_df = audit_df[audit_df[selected_exception]]
                    exception_map = {selected_exception: dashboard_df}

                st.session_state.dashboard_df = dashboard_df
                st.session_state.valid_exception_map = exception_map
                st.session_state.selected_exception = selected_exception 
                    
            if st.session_state.dashboard_df is not None:
                st.subheader("🚨 Exception Output Dataset")
                st.dataframe(safe_display_df(st.session_state.dashboard_df), width="stretch")
    # ------------------------------------------------------------
    # EXPORT SECTION (USES SAME dashboard_df)
    # ------------------------------------------------------------
    if st.session_state.dashboard_df is not None:

        audit_df = st.session_state.audit_df
        exception_map = st.session_state.valid_exception_map
        file_base = st.session_state.file_name.rsplit(".", 1)[0]

        st.subheader("⬇️ Download Selected Exception Report")
        if st.button("Download Selected Exception Report"):
            st.session_state.show_filename_input_1 = True
            st.session_state.download_bytes = prepare_selected_export(
                st.session_state.dashboard_df
            )

        if st.session_state.show_filename_input_1:
            st.markdown("### 📝 File Name")
            filename = st.text_input(
                "Enter file name (without extension)",
                value=f"{file_base}_Exception_Report",
                key="single_exc_filename"
            )
            d1, d2 = st.columns([3,1])

            with d1:
                if filename.strip():
                    st.download_button(
                        "⬇️ Download Excel File",
                        data=st.session_state.download_bytes,
                        file_name=f"{filename.strip()}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
                else:
                    st.warning("⚠️ Please enter a file name to enable download.")
            with d2:
                if st.button("❌ Close Download"):
                    st.session_state.show_filename_input_1=False
                    st.rerun()


        st.subheader("📦 Bulk Exception Download")

        if st.button("📥 Download Bulk Exception Workbook"):
            st.session_state.show_bulk_export = True
        h1,h2 = st.columns([6,1])

        if st.session_state.show_bulk_export:
            with h1:
                exception_map = (
                    {exc: audit_df[audit_df[exc]] for exc in valid_exceptions}
                    if selected_exception == "-- All Exceptions --"
                    else {selected_exception: audit_df}
                )

                selected_excs = st.multiselect(
                    "Select Exceptions",
                    list(exception_map.keys()),
                    default=list(exception_map.keys())
                )

                include_all = st.checkbox(
                    "Include All Exceptions (Combined)",
                    value=True
                )

                if st.button("📂 Generate Single Workbook"):
                    if not include_all and not selected_excs:
                        st.error("❌ Please select at least one exception to download")
                        st.session_state.show_filename_input_2 = False
                    else:
                        st.session_state.show_filename_input_2 = True
                        st.session_state.download_bytes = prepare_single_export(
                            audit_df,
                            exception_map,
                            selected_excs,
                            include_all
                        )
                        # st.session_state.download_type = "bulk_single"
                if st.session_state.show_filename_input_2:
                    st.markdown("### 📝 File Name")
                    filename2 = st.text_input(
                            "Enter file name (without extension)",
                            value=f"{file_base}_All_Exceptions",
                            key="bulk_single_filename"
                        )
                    e1, e2 = st.columns([2,1])
                    with e1:
                        if filename2.strip():
                            st.download_button(
                                    "⬇️ Download Excel File",
                                    data=st.session_state.download_bytes,
                                    file_name=f"{filename2.strip()}.xlsx",
                                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                                )
                        else:
                            st.warning("⚠️ Please enter a file name to enable download.")
                    with e2:
                        if st.button("❌ Close Download"):
                            st.session_state.show_filename_input_2=False
                            st.rerun()

                if st.button("📂 Generate Multiple Workbooks (ZIP)"):
                    if not include_all and not selected_excs:
                        st.error("❌ Please select atleast one exception to Download")
                        st.session_state.show_filename_input_3 = False
                    else:
                        st.session_state.show_filename_input_3=True
                        st.session_state.download_zip = prepare_multi_export(
                            exception_map,
                            selected_excs,
                            file_base
                        )
                if st.session_state.show_filename_input_3:
                    st.markdown("### 📝 File Name")
                    custom_filename = st.text_input(
                            "Enter file name (without extension)",
                            value=f"{file_base}_Exception_Report"
                        )
                    g1, g2 = st.columns([2,1])
                    with g1:
                        if custom_filename.strip():
                                st.download_button(
                                    "⬇️ Download ZIP File",
                                    data=st.session_state.download_zip,
                                    file_name=f"{custom_filename.strip()}.zip",
                                    mime="application/zip"
                                )
                        else:
                            st.warning("⚠️ Please enter a file name to enable download.")
                    with g2:
                        if st.button("❌ Close Zip Download"):
                            st.session_state.show_filename_input_3=False
                            st.rerun()
            with h2:

                if st.button("❌ Close"):
                    st.session_state.show_bulk_export = False
                    st.session_state.show_filename_input_2 = False
                    st.session_state.show_filename_input_3 = False
                    st.rerun()
        st.subheader("📊 Dashboard Preview")
        if st.button("Show Dashboard"):
            st.session_state.show_dashboard_ui=True
        if st.session_state.show_dashboard_ui:
            dashboard_ui(
                st.session_state.dashboard_df,
                st.session_state.exception_cols
            )
            if st.button("❌ Close Dashboard"):
                st.session_state.show_dashboard_ui=False
                st.rerun()


# ------------------------------------------------------------
# REQUEST PAGE ROUTER
# ------------------------------------------------------------
if st.session_state.page == "requests":
    request_page_ui()
    st.stop()
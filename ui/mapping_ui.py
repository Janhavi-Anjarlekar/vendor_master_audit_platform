# ui/mapping_ui.py
import streamlit as st

def column_mapping_ui(columns):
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


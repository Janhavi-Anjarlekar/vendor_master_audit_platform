# exception_requests/request_page.py

import streamlit as st
import pandas as pd
from exception_requests.registry import (
    get_pending_requests,
    mark_request_done,
    delete_request
)

def request_page_ui():
    st.subheader("📌 Pending Exception Requests")

    pending_df = get_pending_requests()

    if pending_df.empty:
        st.info("No pending exception requests.")
    else:
        st.dataframe(
            pending_df[["exception_text", "count", "last_updated"]],
            use_container_width=True
        )

    # ---------------- ADMIN CONTROLS ----------------
    st.subheader("🔒 Admin Controls")

    admin_pwd = st.text_input("Admin Password", type="password")

    if admin_pwd == "admin123":  # 🔴 move to env later

        selected_req = st.selectbox(
            "Select Request",
            pending_df["exception_text"].tolist()
            if not pending_df.empty else []
        )

        c1, c2 = st.columns(2)

        with c1:
            if st.button("✔ Mark Done") and selected_req:
                mark_request_done(selected_req)
                st.success("Marked as DONE")
                st.rerun()

        with c2:
            if st.button("🗑 Delete") and selected_req:
                delete_request(selected_req)
                st.success("Request Deleted")
                st.rerun()

    if st.button("⬅ Back to Dashboard"):
        st.session_state.page = "main"
        st.rerun()

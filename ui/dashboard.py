# ui/dashboard.py
import streamlit as st
import pandas as pd

def dashboard_ui(dashboard_df, exception_cols):

    if dashboard_df is None or dashboard_df.empty:
        st.info("No data available for dashboard.")
        return

    required_cols = {"Severity", "Risk_Score", "Risk_Level"}
    missing = required_cols - set(dashboard_df.columns)

    if missing:
        st.warning(
            f"Dashboard not ready yet. Missing columns: {', '.join(missing)}"
        )
        return          

    st.subheader("📊 Executive Summary")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Vendors", len(dashboard_df))
    c2.metric("Critical Vendors", (dashboard_df["Severity"] == "Critical").sum())
    c3.metric("High Risk Vendors", (dashboard_df["Risk_Level"] == "High Risk").sum())
    c4.metric("Medium Risk Vendors", (dashboard_df["Risk_Level"] == "Medium Risk").sum())

    st.subheader("🔥 Top Risky Vendors")
    st.dataframe(
        dashboard_df.sort_values("Risk_Score", ascending=False).head(10),
        use_container_width=True
    )

    st.subheader("🔎 Drill-Down Analysis")

    f1, f2 = st.columns(2)
    with f1:
        risk_filter = st.selectbox(
            "Risk Level",
            ["All"] + sorted(dashboard_df["Risk_Level"].unique())
        )
    with f2:
        severity_filter = st.selectbox(
            "Severity",
            ["All"] + sorted(dashboard_df["Severity"].unique())
        )

    filtered_df = dashboard_df.copy()

    if risk_filter != "All":
        filtered_df = filtered_df[filtered_df["Risk_Level"] == risk_filter]
    if severity_filter != "All":
        filtered_df = filtered_df[filtered_df["Severity"] == severity_filter]

    st.dataframe(filtered_df, use_container_width=True)

    st.subheader("⚠️ Deep Risk Scoring")

    dashboard_df["Composite_Risk"] = (
        dashboard_df[exception_cols].sum(axis=1)
        .clip(upper=10)
        * dashboard_df["Risk_Score"]
    )

    st.dataframe(dashboard_df[["Composite_Risk"]].describe())

    st.subheader("📌 Exception Analytics")

    exc_summary = {
        col: int(dashboard_df[col].sum())
        for col in exception_cols
    }

    exc_df = (
        pd.DataFrame.from_dict(exc_summary, orient="index", columns=["Exception Count"])
        .sort_values("Exception Count", ascending=False)
    )

    st.dataframe(exc_df)

    st.subheader("🧠 Auto Insights")
    insights = []

    if (dashboard_df["Severity"] == "Critical").mean() > 0.2:
        insights.append("High proportion of critical vendors detected.")

    if dashboard_df["Composite_Risk"].mean() > 50:
        insights.append("Overall vendor master risk is elevated.")

    if insights:
        for i in insights:
            st.warning(i)
    else:
        st.success("No major risk patterns detected.")

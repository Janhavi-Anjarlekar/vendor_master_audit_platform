import streamlit as st


def build_exception_name(same_fields, diff_fields):
    same_part = "_".join(f.upper().replace(" ", "_") for f in same_fields)
    diff_part = "_".join(f.upper().replace(" ", "_") for f in diff_fields)
    
    return f"Same_{same_part}_Different_{diff_part}"

def multi_x_diff_y_ui(mapped_labels):
    st.markdown("### 🔧 Configure Multi-Field Exception")

    col1, col2 = st.columns(2)

    with col1:
        same_fields = st.multiselect(
            "SAME",
            options=mapped_labels,
            key="same_fields"
        )

    with col2:
        diff_fields = st.multiselect(
            "DIFFERENT",
            options=[f for f in mapped_labels if f not in same_fields],
            key="diff_fields"
        )

    if st.button("✅ Apply Rule"):
        if not same_fields or not diff_fields:
            st.error("Please select at least one SAME and one DIFFERENT field")
            return None
        
        return {
            "same": same_fields,
            "different": diff_fields,
            "exception_name": build_exception_name(same_fields, diff_fields)
        }
    
    return None




import pandas as pd

from core.validators import (
    is_missing,
    is_invalid_email,
    is_invalid_contact,
    validate_pan,
    validate_gst,
    extract_pan_from_gst
)
from core.rules import generate_cross_exceptions,normalize_labels,generate_multi_x_diff_y
from core.severity import classify_severity, risk_score, risk_level


def run_audit(df, field_map, multi_x_diff_y_rules=None):
    """
    Run full audit on the dataframe using mapped fields.
    """

    # ----------------------------
    # FIELD-LEVEL VALIDATIONS
    # ----------------------------
    for label, col in field_map.items():
        if not isinstance(col, str):
            continue

        if col not in df.columns:
            continue

        df[f"Missing_{label}"] = is_missing(df[col])

        df[f"Duplicate_{label}"] = (
            ~is_missing(df[col])
            & df[col].duplicated(keep=False)
        )

    # ----------------------------
    # FORMAT VALIDATIONS
    # ----------------------------
    norm = normalize_labels(field_map)

    if "pan" in norm:
        pan_col = df[norm["pan"]]
        df["Invalid_PAN"] = (~validate_pan(pan_col)) & (~is_missing(pan_col))

    if "gst" in norm:
        gst_col = df[norm["gst"]]
        df["Invalid_GST"] = (~validate_gst(gst_col)) & (~is_missing(gst_col))

    if "email" in norm:
        email_col = df[norm["email"]]
        df["Invalid_Email"] = is_invalid_email(email_col) & (~is_missing(email_col))

    if "contact" in norm:
        contact_col = df[norm["contact"]]
        df["Invalid_Contact"] = is_invalid_contact(contact_col) & (~is_missing(contact_col))

    # ----------------------------
    # CROSS FIELD EXCEPTIONS
    # ----------------------------
    df = generate_cross_exceptions(df, field_map)

    # ----------------------------
    # PAN–GST MISMATCH
    # ----------------------------
    if "pan" in norm and "gst" in norm:
        gst_pan = extract_pan_from_gst(df[norm["gst"]])
        df["GST_PAN_Mismatch"] = (
            gst_pan.notna()
            & df[norm["pan"]].notna()
            & (df[norm["pan"]].astype(str).str.upper() != gst_pan)
        )

    # ----------------------------
    # SEVERITY & RISK
    # ----------------------------
    df["Severity"] = df.apply(classify_severity, axis=1)
    df["Risk_Score"] = df["Severity"].apply(risk_score)
    df["Risk_Level"] = df["Risk_Score"].apply(risk_level)

    # ----------------------------
    # MULTI X SAME / MULTI Y DIFFERENT
    # ----------------------------
    # ----------------------------
    # MULTI X SAME / MULTI Y DIFFERENT
    # ----------------------------
    if multi_x_diff_y_rules:
        for rule in multi_x_diff_y_rules:
            if not isinstance(rule, dict):
                continue

            same_labels = rule.get("same", [])
            diff_labels = rule.get("different", [])
            exc_name = rule.get("exception_name")

            if not exc_name or not same_labels or not diff_labels:
                continue

            # Convert labels → actual dataframe columns
            same_cols = [field_map[x] for x in same_labels if x in field_map]
            diff_cols = [field_map[y] for y in diff_labels if y in field_map]

            if same_cols and diff_cols:
                df[exc_name] = generate_multi_x_diff_y(
                    df,
                    same_cols,
                    diff_cols
                ).astype(bool)

    return df

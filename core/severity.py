# core/severity.py

def classify_severity(row):
    if row.get("Invalid_PAN") or row.get("Invalid_GST"):
        return "Critical"
    if row.get("GST_PAN_Mismatch"):
        return "Critical"

    for col in row.index:
        if col.startswith("Duplicate_") and row[col]:
            return "High"

        if col.startswith("Missing_") and row[col]:
            if "pan" in col.lower() or "gst" in col.lower():
                return "Medium"
            if "contact" in col.lower():
                return "Low"
            if "email" in col.lower():
                return "Low"
            return "Medium"

        if col.startswith("Invalid_") and row[col]:
            if "pan" in col.lower() or "gst" in col.lower():
                return "Medium"
            if "contact" in col.lower():
                return "Low"
            if "email" in col.lower():
                return "Low"
            return "Medium"

    return "No Issue"


def risk_score(severity):
    return {"Critical": 30, "High": 20, "Medium": 10}.get(severity, 0)


def risk_level(score):
    if score >= 60:
        return "High Risk"
    if score >= 30:
        return "Medium Risk"
    if score > 0:
        return "Low Risk"
    return "No Risk"

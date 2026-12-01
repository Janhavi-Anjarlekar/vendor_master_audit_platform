import pandas as pd
import re

EMAIL_PATTERN = re.compile(r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$")
PAN_PATTERN = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]{1}$")
GST_PATTERN = re.compile(
    r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9]{1}Z[0-9A-Z]{1}$"
)

def is_missing(series: pd.Series) -> pd.Series:
    return series.isna() | (series.astype(str).str.strip() == "")

def is_invalid_email(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip().str.lower()
    missing = s.isna() | (s == "")
    invalid = ~s.str.match(EMAIL_PATTERN, na=False)
    return (~missing) & invalid

def is_invalid_contact(series: pd.Series) -> pd.Series:
    raw = series.astype(str).str.strip()
    missing = raw.isna() | (raw == "")

    s = raw.str.replace(r"\D", "", regex=True)
    invalid_length = (s.str.len() < 10) | (s.str.len() > 15)
    all_same_digits = s.str.match(r"^(\d)\1+$", na=False)

    return (~missing) & (invalid_length | all_same_digits)

def validate_pan(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip().str.upper()
    missing = s.isna() | (s == "")
    valid = s.str.match(PAN_PATTERN, na=False)
    return ~missing & valid

def validate_gst(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip().str.upper()
    missing = s.isna() | (s == "")
    valid = s.str.match(GST_PATTERN, na=False)
    return (~missing) & valid


def extract_pan_from_gst(series: pd.Series) -> pd.Series:
    return series.astype(str).str.upper().str[2:12]

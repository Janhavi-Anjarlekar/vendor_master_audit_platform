import pandas as pd
from difflib import SequenceMatcher
from datetime import datetime
from pathlib import Path

REQUEST_DB = Path("data/exception_requests.csv")

COLUMNS = [
    "exception_key",
    "exception_text",
    "count",
    "status",
    "last_updated"
]


# ------------------------------------------------------------
# INTERNAL HELPERS
# ------------------------------------------------------------
def _normalize(text: str) -> str:
    return str(text).strip().lower()


def similarity(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, _normalize(a), _normalize(b)).ratio()


def _load_registry() -> pd.DataFrame:
    if REQUEST_DB.exists():
        df = pd.read_csv(REQUEST_DB)
    else:
        df = pd.DataFrame(columns=COLUMNS)
        df.to_csv(REQUEST_DB, index=False)

    # Clean bad rows once
    df = df[df["exception_text"].notna()]
    df = df[df["exception_text"].astype(str).str.strip() != ""]
    return df


def _save_registry(df: pd.DataFrame) -> None:
    df.to_csv(REQUEST_DB, index=False)


# ------------------------------------------------------------
# PUBLIC API (USED BY APP)
# ------------------------------------------------------------
def log_exception_request(user_text: str, threshold: float = 0.7) -> None:
    """
    Store or update exception request.
    Similar requests increment count.
    """
    user_text = user_text.strip()
    if not user_text:
        return

    df = _load_registry()

    for idx, row in df.iterrows():
        if (
            similarity(user_text, row["exception_text"]) >= threshold
            and row["status"] == "PENDING"
        ):
            df.loc[idx, "count"] += 1
            df.loc[idx, "last_updated"] = datetime.now()
            _save_registry(df)
            return

    # No match → insert new
    new_row = {
        "exception_key": user_text.replace(" ", "_").lower(),
        "exception_text": user_text,
        "count": 1,
        "status": "PENDING",
        "last_updated": datetime.now()
    }

    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    _save_registry(df)


def get_pending_count() -> int:
    df = _load_registry()
    return int((df["status"] == "PENDING").sum())


def get_pending_requests() -> pd.DataFrame:
    df = _load_registry()
    return df[df["status"] == "PENDING"].copy()


def mark_request_done(exception_text: str) -> None:
    df = _load_registry()
    df.loc[df["exception_text"] == exception_text, "status"] = "DONE"
    _save_registry(df)


def delete_request(exception_text: str) -> None:
    df = _load_registry()
    df = df[df["exception_text"] != exception_text]
    _save_registry(df)

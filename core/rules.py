import pandas as pd
from itertools import permutations

MAX_CROSS_RULES = 15  # safety cap

def normalize_labels(field_map: dict) -> dict:
    return {k.strip().lower(): v for k, v in field_map.items()}

def generate_cross_exceptions(df: pd.DataFrame, field_map: dict) -> pd.DataFrame:
    norm = normalize_labels(field_map)
    fields = list(norm.keys())

    rule_count = 0

    for base, compare in permutations(fields, 2):
        if rule_count >= MAX_CROSS_RULES:
            break

        base_col = norm[base]
        compare_col = norm[compare]

        if base_col not in df.columns or compare_col not in df.columns:
            continue

        col_name = f"Same_{base.upper()}_Different_{compare.upper()}"

        df[col_name] = (
            df.groupby(base_col)[compare_col]
              .transform("nunique")
              .gt(1)
            & df[base_col].notna()
            & (df[base_col].astype(str).str.strip() != "")
        )

        rule_count += 1

    return df

def generate_multi_x_diff_y(df, same_cols, diff_cols):
    """
    Rows where SAME columns have identical values
    but DIFFERENT columns have more than one unique value
    """
    if not same_cols or not diff_cols:
        return False

    same_key = df[same_cols].astype(str).agg("||".join, axis=1)

    diff_variation = (
        df.groupby(same_key)[diff_cols]
        .transform("nunique")
        .gt(1)
        .any(axis=1)
    )

    return diff_variation
import pandas as pd

REQUIRED_COLUMNS = [
    "State_UT",
    "Type",
    "Region",
    "Pop_2011",
    "SC_Pct",
    "ST_Pct",
    "Curr_LS_MP",
    "Curr_MLA",
]


def validate_raw_dataset(df: pd.DataFrame, expected_pop: int, expected_ls: int) -> None:
    missing = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Schema validation failed. Missing columns: {missing}")

    if len(df) != 36:
        raise ValueError(f"Expected 36 States/UTs, found {len(df)}")

    if df["Pop_2011"].sum() != expected_pop:
        raise ValueError(f"Population mismatch: {df['Pop_2011'].sum()} != {expected_pop}")

    if df["Curr_LS_MP"].sum() != expected_ls:
        raise ValueError(
            f"Current Lok Sabha seat mismatch: {df['Curr_LS_MP'].sum()} != {expected_ls}"
        )

    if (df["SC_Pct"] + df["ST_Pct"] > 100.0).any():
        raise ValueError("Invalid demographic shares: SC_Pct + ST_Pct exceeds 100%")

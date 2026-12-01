import numpy as np
import pandas as pd


def loosemore_hanby_index(df: pd.DataFrame, seat_col: str) -> float:
    """Computes the Loosemore-Hanby index of disproportionality (0 = parity, 1 = max distortion)."""
    pop_share = df["Pop_2011"] / df["Pop_2011"].sum()
    seat_share = df[seat_col] / df[seat_col].sum()
    return float(0.5 * np.abs(pop_share - seat_share).sum())


def compute_regional_summary(df: pd.DataFrame) -> pd.DataFrame:
    summary = df.groupby("Macro_Bloc")[
        [
            "Pop_2011",
            "Curr_LS_MP",
            "Prop_2026_LS_MP",
            "Pure_2011_Pop_LS_Seats",
            "Women_LS_Total",
        ]
    ].sum()

    summary["Pop_Share_%"] = (
        summary["Pop_2011"] / summary["Pop_2011"].sum() * 100
    ).round(2)
    summary["Curr_Seat_Share_%"] = (
        summary["Curr_LS_MP"] / summary["Curr_LS_MP"].sum() * 100
    ).round(2)
    summary["Prop_2026_Seat_Share_%"] = (
        summary["Prop_2026_LS_MP"] / summary["Prop_2026_LS_MP"].sum() * 100
    ).round(2)
    summary["Pure_Pop_Seat_Share_%"] = (
        summary["Pure_2011_Pop_LS_Seats"]
        / summary["Pure_2011_Pop_LS_Seats"].sum()
        * 100
    ).round(2)
    return summary

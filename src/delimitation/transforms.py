import math
import numpy as np
import pandas as pd


def round_half_up(val: float) -> int:
    return int(math.floor(val + 0.5))


def apply_delimitation_models(df: pd.DataFrame, config: dict) -> pd.DataFrame:
    out = df.copy()
    mult = config["legislation"]["proportional_multiplier"]
    w_frac = config["legislation"]["womens_quota_fraction"]
    south_states = config["regions"]["south_india"]

    # 1. 2026 Bill Proportional Seat Expansion (~50%)
    out["Prop_2026_LS_MP"] = out["Curr_LS_MP"].apply(lambda x: round_half_up(x * mult))
    out["Prop_2026_MLA"] = out["Curr_MLA"].apply(
        lambda x: round_half_up(x * mult) if x > 0 else 0
    )

    # 2. SC & ST Vertical Quotas (2011 Census Share)
    out["Prop_LS_SC_Seats"] = (
        out["Prop_2026_LS_MP"] * (out["SC_Pct"] / 100.0)
    ).apply(round_half_up)
    out["Prop_LS_ST_Seats"] = (
        out["Prop_2026_LS_MP"] * (out["ST_Pct"] / 100.0)
    ).apply(round_half_up)
    out["Prop_LS_Gen_Seats"] = (
        out["Prop_2026_LS_MP"] - out["Prop_LS_SC_Seats"] - out["Prop_LS_ST_Seats"]
    )

    # 3. 33% Women's Reservation (Horizontal Quota across SC, ST, General)
    out["Women_LS_Total"] = (out["Prop_2026_LS_MP"] * w_frac).apply(round_half_up)
    out["Women_LS_SC"] = (out["Prop_LS_SC_Seats"] * w_frac).apply(round_half_up)
    out["Women_LS_ST"] = (out["Prop_LS_ST_Seats"] * w_frac).apply(round_half_up)
    out["Women_LS_Gen"] = (
        out["Women_LS_Total"] - out["Women_LS_SC"] - out["Women_LS_ST"]
    )
    out["Women_MLA_Total"] = (out["Prop_2026_MLA"] * w_frac).apply(round_half_up)

    # 4. Pure 2011 Population Redistribution Model (Counterfactual without 1971 Freeze)
    total_pop = out["Pop_2011"].sum()
    total_prop_ls = out["Prop_2026_LS_MP"].sum()
    out["Pure_2011_Pop_LS_Seats"] = (
        (out["Pop_2011"] / total_pop) * total_prop_ls
    ).apply(round_half_up)
    out["Seat_Delta_Bill_vs_PurePop"] = (
        out["Prop_2026_LS_MP"] - out["Pure_2011_Pop_LS_Seats"]
    )

    # 5. Representation Load (Citizens per Representative)
    out["Pop_Per_MP_Current"] = (out["Pop_2011"] / out["Curr_LS_MP"]).round(0).astype(int)
    out["Pop_Per_MP_2026_Bill"] = (
        (out["Pop_2011"] / out["Prop_2026_LS_MP"]).round(0).astype(int)
    )
    out["Pop_Per_MLA_Current"] = np.where(
        out["Curr_MLA"] > 0, (out["Pop_2011"] / out["Curr_MLA"]).round(0), 0
    ).astype(int)
    out["Pop_Per_MLA_2026_Bill"] = np.where(
        out["Prop_2026_MLA"] > 0, (out["Pop_2011"] / out["Prop_2026_MLA"]).round(0), 0
    ).astype(int)

    # 6. Geopolitical Bloc Tagging
    out["Macro_Bloc"] = np.where(
        out["State_UT"].isin(south_states), "South India", "Rest of India"
    )

    return out

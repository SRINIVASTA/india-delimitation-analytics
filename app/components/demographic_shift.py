import math
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


def _round_half_up(val: float) -> int:
    return int(math.floor(val + 0.5))


def render_demographic_shift_tab(df_full: pd.DataFrame, df_filtered: pd.DataFrame) -> None:
    """Renders Tab 6 comparing 2011 Census vs. 2026 Projected Population outcomes."""
    st.subheader("📊 2011 Census vs. 2026 Projected Population Impact")
    st.caption(
        "Evaluates how 15 years of uneven population growth (2011 → 2026) widens the gap "
        "between the 2026 Bill's 1.5x proportional freeze and an uncapped population redistribution."
    )

    if "Pop_2026_Proj" not in df_full.columns:
        st.error("Missing `Pop_2026_Proj` column in `data/raw/census_2011_seed.csv`.")
        return

    # Compute 2026 pure population seats & representation burden across full dataset
    total_pop_2026 = df_full["Pop_2026_Proj"].sum()
    total_ls_2026_bill = df_full["Prop_2026_LS_MP"].sum()

    calc_df = df_full.copy()
    calc_df["Pure_2026_Pop_LS_Seats"] = (
        (calc_df["Pop_2026_Proj"] / total_pop_2026) * total_ls_2026_bill
    ).apply(_round_half_up)
    calc_df["Bill_vs_Pure2026_Delta"] = (
        calc_df["Prop_2026_LS_MP"] - calc_df["Pure_2026_Pop_LS_Seats"]
    )
    calc_df["Pop_Per_MP_2026_Proj"] = (
        (calc_df["Pop_2026_Proj"] / calc_df["Prop_2026_LS_MP"]).round(0).astype(int)
    )
    calc_df["Pop_Growth_2011_2026_%"] = (
        ((calc_df["Pop_2026_Proj"] - calc_df["Pop_2011"]) / calc_df["Pop_2011"]) * 100
    ).round(1)

    # Top KPI comparison cards
    south_2026_seats = int(
        calc_df.loc[calc_df["Macro_Bloc"] == "South India", "Pure_2026_Pop_LS_Seats"].sum()
    )
    south_bill_seats = int(
        calc_df.loc[calc_df["Macro_Bloc"] == "South India", "Prop_2026_LS_MP"].sum()
    )
    rest_2026_seats = int(
        calc_df.loc[calc_df["Macro_Bloc"] == "Rest of India", "Pure_2026_Pop_LS_Seats"].sum()
    )

    pop_share_2026 = calc_df["Pop_2026_Proj"] / total_pop_2026
    seat_share_bill = calc_df["Prop_2026_LS_MP"] / total_ls_2026_bill
    lh_against_2026 = float(0.5 * np.abs(pop_share_2026 - seat_share_bill).sum())

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("2026 Projected Population", f"{total_pop_2026 / 1e7:.2f} Cr", "+18.2% since 2011")
    k2.metric(
        "South India Seats (Pure 2026 Pop)",
        f"{south_2026_seats} seats",
        f"{south_2026_seats - south_bill_seats} vs. 2026 Bill ({south_bill_seats})",
    )
    k3.metric(
        "Rest-to-South Ratio (Pure 2026)",
        f"{rest_2026_seats / max(south_2026_seats, 1):.2f} : 1",
        "vs. 3.23 : 1 under 2026 Bill",
    )
    k4.metric(
        "LH Disproportionality (vs. 2026 Pop)",
        f"{lh_against_2026:.3f}",
        "Up from 0.064 (vs. 2011)",
        delta_color="inverse",
    )

    st.divider()

    # Filter to active regions selected in sidebar
    view_df = calc_df[calc_df["State_UT"].isin(df_filtered["State_UT"])].copy()

    col1, col2 = st.columns([1.2, 1])
    with col1:
        # Diverging bar chart showing winners/losers: 2026 Bill vs Pure 2026 Population
        movers = view_df[view_df["Bill_vs_Pure2026_Delta"] != 0].sort_values(
            "Bill_vs_Pure2026_Delta"
        )
        fig_delta = px.bar(
            movers,
            x="Bill_vs_Pure2026_Delta",
            y="State_UT",
            orientation="h",
            color="Macro_Bloc",
            title="Federal Protection Buffer: 2026 Bill Seats minus Pure 2026 Pop Seats",
            labels={
                "Bill_vs_Pure2026_Delta": "Net Seat Difference (+ = Protected by Bill, - = Capped by Bill)",
                "State_UT": "State / UT",
            },
            color_discrete_sequence=["#ff7f0e", "#1f77b4"],
            height=540,
        )
        fig_delta.add_vline(x=0, line_dash="dash", line_color="#64748B")
        st.plotly_chart(fig_delta, use_container_width=True)

    with col2:
        st.markdown("#### State-Level 2011 vs. 2026 Comparison")
        cols_to_show = [
            "State_UT",
            "Pop_Growth_2011_2026_%",
            "Prop_2026_LS_MP",
            "Pure_2011_Pop_LS_Seats",
            "Pure_2026_Pop_LS_Seats",
            "Bill_vs_Pure2026_Delta",
            "Pop_Per_MP_2026_Proj",
        ]
        st.dataframe(
            view_df[cols_to_show].sort_values("Prop_2026_LS_MP", ascending=False),
            use_container_width=True,
            hide_index=True,
            height=500,
        )

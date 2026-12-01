import pandas as pd
import plotly.express as px
import streamlit as st

TOTAL_DEVOLVED_POOL_LAKH_CR = 15.26
TOTAL_GROSS_CENTRAL_POOL_LAKH_CR = 37.22


def render_gdp_fiscal_tab(df_full: pd.DataFrame, df_filtered: pd.DataFrame) -> None:
    """Renders Tab 7: South vs. Non-South GDP, Growth, Tax Contributions & 16th FC Devolution."""
    st.subheader("💰 State GDP Growth & Centre–State Fiscal Transfers (South vs. Other Than South)")
    st.caption(
        "Compares South India (5 States) vs. Rest of India (31 States/UTs) across GSDP, "
        "Central Tax Contributions, and 16th Finance Commission (2026–31) Tax Devolution (₹15.26 Lakh Cr Pool)."
    )

    required_cols = {
        "GSDP_Lakh_Cr",
        "GSDP_Growth_Pct",
        "Central_Tax_Contrib_Pct",
        "FC16_Devolution_Pct",
        "Pop_2026_Proj",
    }
    if not required_cols.issubset(set(df_full.columns)):
        st.error(f"Missing required columns in CSV: {required_cols - set(df_full.columns)}")
        return

    calc_df = df_full.copy()
    total_gsdp = calc_df["GSDP_Lakh_Cr"].sum()

    # Aggregate Monetary Flows (₹ Lakh Crore)
    calc_df["Est_Tax_Paid_to_Centre_LCr"] = (
        (calc_df["Central_Tax_Contrib_Pct"] / 100.0) * TOTAL_GROSS_CENTRAL_POOL_LAKH_CR
    ).round(2)
    calc_df["FC16_Tax_Received_LCr"] = (
        (calc_df["FC16_Devolution_Pct"] / 100.0) * TOTAL_DEVOLVED_POOL_LAKH_CR
    ).round(2)
    calc_df["Net_Fiscal_Transfer_LCr"] = (
        calc_df["FC16_Tax_Received_LCr"] - calc_df["Est_Tax_Paid_to_Centre_LCr"]
    ).round(2)

    # Per-Citizen (Per Capita in ₹) Metrics
    calc_df["Per_Capita_GSDP_INR"] = (
        (calc_df["GSDP_Lakh_Cr"] * 1e12) / calc_df["Pop_2026_Proj"]
    ).round(0).astype(int)
    calc_df["Tax_Paid_Per_Citizen_INR"] = (
        (calc_df["Est_Tax_Paid_to_Centre_LCr"] * 1e12) / calc_df["Pop_2026_Proj"]
    ).round(0).astype(int)
    calc_df["Tax_Recv_Per_Citizen_INR"] = (
        (calc_df["FC16_Tax_Received_LCr"] * 1e12) / calc_df["Pop_2026_Proj"]
    ).round(0).astype(int)

    # Bloc Aggregations: South India vs. Rest of India (Other Than South)
    south_mask = calc_df["Macro_Bloc"] == "South India"
    rest_mask = ~south_mask

    s_pop = calc_df.loc[south_mask, "Pop_2026_Proj"].sum()
    r_pop = calc_df.loc[rest_mask, "Pop_2026_Proj"].sum()

    s_gsdp = calc_df.loc[south_mask, "GSDP_Lakh_Cr"].sum()
    r_gsdp = calc_df.loc[rest_mask, "GSDP_Lakh_Cr"].sum()

    s_paid = calc_df.loc[south_mask, "Est_Tax_Paid_to_Centre_LCr"].sum()
    r_paid = calc_df.loc[rest_mask, "Est_Tax_Paid_to_Centre_LCr"].sum()

    s_recv = calc_df.loc[south_mask, "FC16_Tax_Received_LCr"].sum()
    r_recv = calc_df.loc[rest_mask, "FC16_Tax_Received_LCr"].sum()

    s_paid_pc = (s_paid * 1e12) / s_pop
    r_paid_pc = (r_paid * 1e12) / r_pop
    s_recv_pc = (s_recv * 1e12) / s_pop
    r_recv_pc = (r_recv * 1e12) / r_pop

    st.markdown("#### 🧭 South India (5 States) vs. Other Than South (31 States/UTs)")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric(
        "GSDP Share (South vs. Others)",
        f"31.0% vs. 69.0%",
        f"₹{s_gsdp:.1f}L Cr vs. ₹{r_gsdp:.1f}L Cr",
    )
    k2.metric(
        "Tax Paid / Citizen (South vs. Others)",
        f"₹{s_paid_pc:,.0f} vs. ₹{r_paid_pc:,.0f}",
        f"South pays {s_paid_pc / r_paid_pc:.2f}x per citizen",
    )
    k3.metric(
        "16th FC Devolved / Citizen",
        f"₹{s_recv_pc:,.0f} vs. ₹{r_recv_pc:,.0f}",
        f"South gets 17.0% vs. Others 83.0% of pool",
    )
    k4.metric(
        "Net Outflow / Citizen (South vs. Others)",
        f"-₹{s_paid_pc - s_recv_pc:,.0f} vs. -₹{r_paid_pc - r_recv_pc:,.0f}",
        f"South net outflow is {(s_paid_pc - s_recv_pc) / (r_paid_pc - r_recv_pc):.2f}x higher",
        delta_color="inverse",
    )

    st.divider()

    view_df = calc_df[calc_df["State_UT"].isin(df_filtered["State_UT"])].copy()

    col_left, col_right = st.columns([1.15, 1])
    with col_left:
        states_only = view_df[view_df["Type"] == "State"].sort_values("Net_Fiscal_Transfer_LCr")
        fig_net = px.bar(
            states_only,
            x="Net_Fiscal_Transfer_LCr",
            y="State_UT",
            orientation="h",
            color="Macro_Bloc",
            title="Net Centre–State Fiscal Flow (₹ Lakh Cr): Received minus Paid",
            labels={
                "Net_Fiscal_Transfer_LCr": "Net Fiscal Flow (₹ Lakh Cr | - = Contributor, + = Recipient)",
                "State_UT": "State",
            },
            color_discrete_sequence=["#ff7f0e", "#1f77b4"],
            height=580,
        )
        fig_net.add_vline(x=0, line_dash="dash", line_color="#64748B")
        st.plotly_chart(fig_net, use_container_width=True)

    with col_right:
        fig_gdp = px.scatter(
            view_df[view_df["Type"] == "State"],
            x="GSDP_Lakh_Cr",
            y="GSDP_Growth_Pct",
            size="Prop_2026_LS_MP",
            color="Macro_Bloc",
            hover_name="State_UT",
            title="State GSDP (₹ Lakh Cr) vs. Nominal Growth (%) [Bubble = 2026 MPs]",
            labels={
                "GSDP_Lakh_Cr": "State GSDP (₹ Lakh Crore)",
                "GSDP_Growth_Pct": "Nominal GSDP Growth (%)",
            },
            color_discrete_sequence=["#ff7f0e", "#1f77b4"],
            height=300,
        )
        st.plotly_chart(fig_gdp, use_container_width=True)

        st.markdown("#### Per-Citizen & State Fiscal Leaderboard")
        display_cols = [
            "State_UT",
            "GSDP_Lakh_Cr",
            "GSDP_Growth_Pct",
            "Tax_Paid_Per_Citizen_INR",
            "Tax_Recv_Per_Citizen_INR",
        ]
        st.dataframe(
            view_df[display_cols].sort_values("Tax_Paid_Per_Citizen_INR", ascending=False),
            use_container_width=True,
            hide_index=True,
            height=240,
        )

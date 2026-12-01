import pandas as pd
import plotly.express as px
import streamlit as st

# FY 2026-27 Divisible Tax Pool Devolved to States (16th Finance Commission 41% Pool, ₹ Lakh Crore)
TOTAL_DEVOLVED_POOL_LAKH_CR = 15.26
# Estimated Gross Central Tax Pool Attributable to States (₹ Lakh Crore)
TOTAL_GROSS_CENTRAL_POOL_LAKH_CR = 37.22


def render_gdp_fiscal_tab(df_full: pd.DataFrame, df_filtered: pd.DataFrame) -> None:
    """Renders Tab 7: State GSDP, Growth, Tax Contributions vs. 16th FC Devolution (South vs. North)."""
    st.subheader("💰 State GDP Growth & Centre–State Fiscal Transfers (16th Finance Commission)")
    st.caption(
        "Compares State GSDP, Nominal Growth, Estimated Central Tax Contributions, and "
        "16th Finance Commission (2026–31) Tax Devolution (41% Divisible Pool = ₹15.26 Lakh Cr)."
    )

    required_cols = {"GSDP_Lakh_Cr", "GSDP_Growth_Pct", "Central_Tax_Contrib_Pct", "FC16_Devolution_Pct"}
    if not required_cols.issubset(set(df_full.columns)):
        st.error(f"Missing economic columns in CSV: {required_cols - set(df_full.columns)}")
        return

    calc_df = df_full.copy()
    total_gsdp = calc_df["GSDP_Lakh_Cr"].sum()
    calc_df["GSDP_Share_%"] = (calc_df["GSDP_Lakh_Cr"] / total_gsdp * 100).round(2)

    # Monetary Flows (in ₹ Lakh Crore)
    calc_df["Est_Tax_Paid_to_Centre_LCr"] = (
        (calc_df["Central_Tax_Contrib_Pct"] / 100.0) * TOTAL_GROSS_CENTRAL_POOL_LAKH_CR
    ).round(2)
    calc_df["FC16_Tax_Received_LCr"] = (
        (calc_df["FC16_Devolution_Pct"] / 100.0) * TOTAL_DEVOLVED_POOL_LAKH_CR
    ).round(2)
    calc_df["Net_Fiscal_Transfer_LCr"] = (
        calc_df["FC16_Tax_Received_LCr"] - calc_df["Est_Tax_Paid_to_Centre_LCr"]
    ).round(2)

    # Return per ₹1 Contributed to Centre
    calc_df["Return_Per_Rupee_Paid"] = (
        calc_df["FC16_Tax_Received_LCr"] / calc_df["Est_Tax_Paid_to_Centre_LCr"].replace(0, 0.01)
    ).round(2)

    # South vs Rest KPIs
    south_mask = calc_df["Macro_Bloc"] == "South India"
    south_gsdp = calc_df.loc[south_mask, "GSDP_Lakh_Cr"].sum()
    south_gsdp_share = (south_gsdp / total_gsdp) * 100
    south_tax_paid = calc_df.loc[south_mask, "Est_Tax_Paid_to_Centre_LCr"].sum()
    south_tax_recv = calc_df.loc[south_mask, "FC16_Tax_Received_LCr"].sum()
    south_return_per_rupee = south_tax_recv / max(south_tax_paid, 0.01)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Combined State GSDP", f"₹{total_gsdp:,.1f} L Cr", f"South Share: {south_gsdp_share:.1f}%")
    k2.metric(
        "South India Tax Paid to Centre",
        f"₹{south_tax_paid:.2f} L Cr",
        f"{calc_df.loc[south_mask, 'Central_Tax_Contrib_Pct'].sum():.1f}% of Central Pool",
    )
    k3.metric(
        "South India Tax Devolution (16th FC)",
        f"₹{south_tax_recv:.2f} L Cr",
        f"{calc_df.loc[south_mask, 'FC16_Devolution_Pct'].sum():.2f}% of Divisible Pool",
    )
    k4.metric(
        "South India Return per ₹1 Paid",
        f"₹{south_return_per_rupee:.2f}",
        f"Net Outflow: ₹{south_tax_paid - south_tax_recv:.2f} L Cr/yr",
        delta_color="inverse",
    )

    st.divider()

    view_df = calc_df[calc_df["State_UT"].isin(df_filtered["State_UT"])].copy()

    col_left, col_right = st.columns([1.15, 1])
    with col_left:
        # Net Fiscal Flow Diverging Chart (+ = Net Recipient, - = Net Contributor)
        states_only = view_df[view_df["Type"] == "State"].sort_values("Net_Fiscal_Transfer_LCr")
        fig_net = px.bar(
            states_only,
            x="Net_Fiscal_Transfer_LCr",
            y="State_UT",
            orientation="h",
            color="Macro_Bloc",
            title="Net Centre–State Fiscal Flow (₹ Lakh Cr): Devolved Received minus Paid",
            labels={
                "Net_Fiscal_Transfer_LCr": "Net Fiscal Balance (₹ Lakh Cr | - = Net Contributor, + = Net Recipient)",
                "State_UT": "State",
            },
            color_discrete_sequence=["#ff7f0e", "#1f77b4"],
            height=580,
        )
        fig_net.add_vline(x=0, line_dash="dash", line_color="#64748B")
        st.plotly_chart(fig_net, use_container_width=True)

    with col_right:
        # GSDP Size vs Growth Rate Bubble Chart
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

        st.markdown("#### State Economic & Fiscal Devolution Table")
        display_cols = [
            "State_UT",
            "GSDP_Lakh_Cr",
            "GSDP_Growth_Pct",
            "Est_Tax_Paid_to_Centre_LCr",
            "FC16_Tax_Received_LCr",
            "Return_Per_Rupee_Paid",
        ]
        st.dataframe(
            view_df[display_cols].sort_values("GSDP_Lakh_Cr", ascending=False),
            use_container_width=True,
            hide_index=True,
            height=240,
        )

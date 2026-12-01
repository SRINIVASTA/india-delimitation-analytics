import pandas as pd
import plotly.express as px
import streamlit as st

# Uniform 2026 Revised Lok Sabha MP Package (₹ Lakhs per Month / Year)
MP_TOTAL_MONTHLY_LAKH = 2.86
MP_TOTAL_ANNUAL_LAKH = MP_TOTAL_MONTHLY_LAKH * 12  # ₹34.32 Lakh / yr
MP_ANNUAL_PERKS_SECURITY_LAKH = 30.00  # Housing, travel, CGHS & baseline PSO security
MLA_ANNUAL_PERKS_SECURITY_LAKH = 12.00  # State quarters, travel, medical & PSO security
MPLADS_ANNUAL_CR = 5.00  # ₹5 Crore / yr constituency development fund (non-personal)

# State-Wise Approximate Monthly MLA Package (Basic Salary + Fixed Allowances in ₹ Lakhs/Month)
STATE_MLA_MONTHLY_LAKH = {
    "Himachal Pradesh": 2.80,
    "Telangana": 2.50,
    "Maharashtra": 2.35,
    "Uttar Pradesh": 1.95,
    "Haryana": 1.90,
    "Tamil Nadu": 1.80,
    "Uttarakhand": 1.80,
    "Rajasthan": 1.75,
    "Jharkhand": 1.75,
    "Karnataka": 1.70,
    "Gujarat": 1.65,
    "Andhra Pradesh": 1.60,
    "Madhya Pradesh": 1.60,
    "Bihar": 1.55,
    "Chhattisgarh": 1.55,
    "Goa": 1.50,
    "West Bengal": 1.45,
    "Punjab": 1.45,
    "Jammu & Kashmir": 1.40,
    "Odisha": 1.35,
    "Assam": 1.30,
    "Sikkim": 1.25,
    "Arunachal Pradesh": 1.20,
    "Meghalaya": 1.20,
    "Manipur": 1.15,
    "Mizoram": 1.15,
    "Nagaland": 1.15,
    "Tripura": 1.10,
    "Puducherry": 1.05,
    "Kerala": 0.98,
    "Delhi": 0.90,
}


def render_legislator_expenses_tab(df_full: pd.DataFrame, df_filtered: pd.DataFrame) -> None:
    """Renders Tab 7: MP & MLA Income, Security/Housing Perks Toggle & 2026 Exchequer Cost."""
    st.subheader("💵 MP & MLA Personal Income, Security Perks & 2026 Exchequer Cost")
    st.caption(
        "Compares direct cash salary/allowances against full exchequer cost "
        "(including rent-free housing, travel, CGHS medical & baseline PSO security)."
    )

    include_perks = st.checkbox(
        "Include In-Kind Perks & Baseline Security Overhead (+₹30.0L/yr per MP, +₹12.0L/yr per MLA for housing, travel & PSO security)",
        value=False,
        key="toggle_legislator_perks",
    )

    mp_annual_rate = MP_TOTAL_ANNUAL_LAKH + (
        MP_ANNUAL_PERKS_SECURITY_LAKH if include_perks else 0.0
    )
    mla_perk_addon = MLA_ANNUAL_PERKS_SECURITY_LAKH if include_perks else 0.0

    calc_df = df_full.copy()
    calc_df["New_MPs_Added"] = calc_df["Prop_2026_LS_MP"] - calc_df["Curr_LS_MP"]
    calc_df["New_MLAs_Added"] = calc_df["Prop_2026_MLA"] - calc_df["Curr_MLA"]

    # Map State MLA Monthly Pay (0 for UTs without an Assembly)
    calc_df["MLA_Monthly_Cash_Lakh"] = calc_df.apply(
        lambda r: STATE_MLA_MONTHLY_LAKH.get(r["State_UT"], 1.30) if r["Curr_MLA"] > 0 else 0.0,
        axis=1,
    )
    calc_df["MLA_Effective_Monthly_Lakh"] = (
        calc_df["MLA_Monthly_Cash_Lakh"] + (mla_perk_addon / 12.0)
    ).round(2)
    calc_df["MLA_Effective_Annual_Lakh"] = (
        (calc_df["MLA_Monthly_Cash_Lakh"] * 12) + mla_perk_addon
    ).round(2)

    # Added Annual Exchequer Cost (in ₹ Crore)
    calc_df["Added_MP_Cost_Cr"] = (
        (calc_df["New_MPs_Added"] * mp_annual_rate) / 100.0
    ).round(2)
    calc_df["Added_MLA_Cost_Cr"] = (
        (calc_df["New_MLAs_Added"] * calc_df["MLA_Effective_Annual_Lakh"]) / 100.0
    ).round(2)
    calc_df["Total_Added_Cost_Cr"] = (
        calc_df["Added_MP_Cost_Cr"] + calc_df["Added_MLA_Cost_Cr"]
    ).round(2)
    calc_df["Added_MPLADS_Fund_Cr"] = (calc_df["New_MPs_Added"] * MPLADS_ANNUAL_CR).round(2)

    # MLA Income Multiple vs. State Per-Capita GSDP
    if {"GSDP_Lakh_Cr", "Pop_2026_Proj"}.issubset(set(calc_df.columns)):
        per_cap_gsdp_lakh = (calc_df["GSDP_Lakh_Cr"] * 1e7) / calc_df["Pop_2026_Proj"]
        calc_df["MLA_to_Citizen_Ratio"] = (
            calc_df["MLA_Effective_Annual_Lakh"] / per_cap_gsdp_lakh
        ).round(1)
    else:
        calc_df["MLA_to_Citizen_Ratio"] = 0.0

    # Top KPIs
    mp_monthly_display = mp_annual_rate / 12.0
    total_added_mp_cr = calc_df["Added_MP_Cost_Cr"].sum()
    total_added_mla_cr = calc_df["Added_MLA_Cost_Cr"].sum()
    total_added_cost_cr = calc_df["Total_Added_Cost_Cr"].sum()
    total_added_mplads_cr = calc_df["Added_MPLADS_Fund_Cr"].sum()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric(
        "1 Lok Sabha MP Cost" + (" (+Perks)" if include_perks else " (Cash)"),
        f"₹{mp_monthly_display:.2f} L / mo",
        f"₹{mp_annual_rate:.2f} L / yr per MP",
    )
    k2.metric(
        "Added Annual MP Cost",
        f"₹{total_added_mp_cr:.2f} Cr / yr",
        f"+{int(calc_df['New_MPs_Added'].sum())} new Lok Sabha MPs",
    )
    k3.metric(
        "Added Annual MLA Cost",
        f"₹{total_added_mla_cr:.2f} Cr / yr",
        f"+{int(calc_df['New_MLAs_Added'].sum())} new State/UT MLAs",
    )
    k4.metric(
        "Total New Exchequer Cost",
        f"₹{total_added_cost_cr:.2f} Cr / yr",
        f"+₹{total_added_mplads_cr:,.0f} Cr/yr MPLADS Fund",
    )

    st.divider()

    view_df = calc_df[
        (calc_df["State_UT"].isin(df_filtered["State_UT"])) & (calc_df["Curr_MLA"] > 0)
    ].copy()

    col1, col2 = st.columns([1.15, 1])
    with col1:
        top_pay = view_df.sort_values("MLA_Effective_Monthly_Lakh", ascending=True)
        fig_mla = px.bar(
            top_pay,
            x="MLA_Effective_Monthly_Lakh",
            y="State_UT",
            orientation="h",
            color="Macro_Bloc",
            title=(
                "Effective Monthly MLA Cost by State (₹ Lakhs / Month)"
                + (" [Includes Perks & Security]" if include_perks else " [Cash Salary & Allowances]")
            ),
            labels={
                "MLA_Effective_Monthly_Lakh": "Monthly MLA Package / Cost (₹ Lakhs)",
                "State_UT": "State / UT",
            },
            color_discrete_sequence=["#ff7f0e", "#1f77b4"],
            height=620,
        )
        fig_mla.add_vline(
            x=mp_monthly_display,
            line_dash="dash",
            line_color="#DC2626",
            annotation_text=f"Lok Sabha MP (₹{mp_monthly_display:.2f}L)",
        )
        st.plotly_chart(fig_mla, use_container_width=True)

    with col2:
        st.markdown("#### State-Wise Expansion Cost & Citizen Income Multiple")
        display_cols = [
            "State_UT",
            "MLA_Effective_Monthly_Lakh",
            "MLA_to_Citizen_Ratio",
            "Added_MP_Cost_Cr",
            "Added_MLA_Cost_Cr",
            "Total_Added_Cost_Cr",
        ]
        st.dataframe(
            view_df[display_cols].sort_values("Total_Added_Cost_Cr", ascending=False),
            use_container_width=True,
            hide_index=True,
            height=450,
        )
        st.info(
            "**Security & VIP Note:** Ordinary MPs/MLAs receive only baseline constituency police/PSO cover "
            "(included when toggled above). High-threat **Y+/Z/Z+ CRPF/NSG security** (₹1.5–₹5.0 Cr/yr per protectee) "
            "is assigned strictly via Intelligence Bureau threat assessments."
        )

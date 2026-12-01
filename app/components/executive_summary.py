import pandas as pd
import streamlit as st


def render_executive_summary(
    df_full: pd.DataFrame, womens_pct: int, lh_bill: float, lh_pure: float
) -> None:
    """Renders a dynamic Executive Summary & Methodology expander at the bottom of the app."""
    total_curr_ls = int(df_full["Curr_LS_MP"].sum())
    total_prop_ls = int(df_full["Prop_2026_LS_MP"].sum())
    total_prop_mla = int(df_full["Prop_2026_MLA"].sum())
    total_women_ls = int(df_full["Women_LS_Total"].sum())
    total_women_mla = int(df_full["Women_MLA_Total"].sum())

    south_df = df_full[df_full["Macro_Bloc"] == "South India"]
    rest_df = df_full[df_full["Macro_Bloc"] == "Rest of India"]
    south_share = (south_df["Prop_2026_LS_MP"].sum() / total_prop_ls) * 100
    pure_south_share = (
        south_df["Pure_2011_Pop_LS_Seats"].sum()
        / df_full["Pure_2011_Pop_LS_Seats"].sum()
    ) * 100
    ratio = rest_df["Prop_2026_LS_MP"].sum() / south_df["Prop_2026_LS_MP"].sum()

    with st.expander("📖 Executive Summary & Data Science Methodology", expanded=False):
        st.markdown(
            f"""
            ### 1. Executive Summary of Live Simulation Findings
            * **North–South Federal Balance Preserved:** Under the **Constitution (132nd Amendment) Bill, 2026** and **Delimitation (Second) Bill, 2026**, seats expand proportionally (`{total_curr_ls} → {total_prop_ls}` Lok Sabha MPs; `{total_prop_mla:,}` State/UT MLAs) rather than redistributing purely by population. South India's five states retain **{south_share:.2f}%** of Lok Sabha seats (compared to **{pure_south_share:.2f}%** under an uncapped 2011 population model), keeping the Rest-of-India to South seat ratio at **{ratio:.2f} : 1**.
            * **Horizontal {womens_pct}% Women's Reservation:** Modeling the **106th Constitutional Amendment Act (Nari Shakti Vandan Adhiniyam)** on the expanded legislature allocates **{total_women_ls} Women MPs** in the Lok Sabha and **{total_women_mla:,} Women MLAs** across State Assemblies—applied horizontally within existing **Scheduled Caste (SC)** and **Scheduled Tribe (ST)** quotas.
            * **Malapportionment vs. Federal Stability:** While proportional expansion protects southern states from losing parliamentary representation, the **Loosemore–Hanby Disproportionality Index** remains at **{lh_bill:.3f}** (vs. **{lh_pure:.3f}** under pure population parity).

            ### 2. Data Science Pipeline & Statutory Assumptions
            * **Statutory Baseline (`Pop_2011`):** Uses the audited **2011 Census of India (`1,210,854,977`)**—the exact legal baseline mandated by the November 2026 Delimitation Bills—adjusted for post-2014 state reorganizations (Andhra Pradesh/Telangana, J&K/Ladakh, and merged DNH & DD).
            * **Rounding Convention:** State-level seat allocations apply standard half-up rounding (`floor(x + 0.5)`), explaining why summing individual state expansions produces `{total_prop_ls}` Lok Sabha seats compared to the aggregate `816` national benchmark.
            * **Caveat:** Because India's next decennial Census is scheduled for **2027**, this model isolates the statutory 2011 legal baseline rather than post-2011 demographic projections.
            """
        )

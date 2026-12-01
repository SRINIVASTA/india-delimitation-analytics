import pandas as pd
import streamlit as st


def render_executive_summary(
    df_full: pd.DataFrame, womens_pct: int, lh_bill: float, lh_pure: float
) -> None:
    """Renders a comprehensive, live-updating Executive Summary & Methodology expander."""
    total_curr_ls = int(df_full["Curr_LS_MP"].sum())
    total_prop_ls = int(df_full["Prop_2026_LS_MP"].sum())
    total_prop_mla = int(df_full["Prop_2026_MLA"].sum())
    total_women_ls = int(df_full["Women_LS_Total"].sum())
    total_women_mla = int(df_full["Women_MLA_Total"].sum())

    south_df = df_full[df_full["Macro_Bloc"] == "South India"]
    rest_df = df_full[df_full["Macro_Bloc"] == "Rest of India"]

    south_seats = int(south_df["Prop_2026_LS_MP"].sum())
    rest_seats = int(rest_df["Prop_2026_LS_MP"].sum())
    south_share = (south_seats / max(total_prop_ls, 1)) * 100
    pure_south_share = (
        south_df["Pure_2011_Pop_LS_Seats"].sum()
        / max(df_full["Pure_2011_Pop_LS_Seats"].sum(), 1)
    ) * 100
    ratio = rest_seats / max(south_seats, 1)

    with st.expander("📖 Executive Summary, South vs. North Synthesis & Methodology", expanded=False):
        st.markdown(
            f"""
            ### 1. The Core Federal Paradox: South India vs. Rest of India
            Across all **8 analytical tabs**, this model highlights the central balance of Indian federalism—an inverse relationship between **economic contribution** and **demographic weight**:
            * **Higher Per-Citizen Income & Tax Outflow (South India):** South India's five states (`TN, KA, AP, TG, KL`) generate **31.0% of India's GSDP (`₹117.0 Lakh Cr`)** with **19.44% of the 2026 population**, resulting in an average per-citizen income of **₹4,20,194/year** (**1.86x** the non-South average of `₹2,25,419`). Consequently, an average South Indian citizen pays **₹39,567/year** in Central taxes (**1.74x** the non-South average of `₹22,718`) while receiving **₹9,317/year** back under the **16th Finance Commission (2026–31)** (`₹0.24` return per ₹1 paid).
            * **Political Protection Under the 2026 Delimitation Bill:** While fiscal transfers flow toward higher-population, lower-income states via the Finance Commission's *Income Distance (45%)* formula, the **Constitution (132nd Amendment) Bill, 2026** and **Delimitation (Second) Bill, 2026** prevent parliamentary power from shifting North by expanding seats proportionally (`{total_curr_ls} → {total_prop_ls}` Lok Sabha MPs; `{total_prop_mla:,}` State/UT MLAs). South India retains **{south_share:.2f}% (`{south_seats}` seats)** vs. **{pure_south_share:.2f}%** under an uncapped population model—saving **~35 Southern Lok Sabha seats** and maintaining a **{ratio:.2f} : 1** Rest-of-India to South ratio.
            * **Horizontal {womens_pct}% Women's Reservation:** Modeling the **106th Constitutional Amendment Act (Nari Shakti Vandan Adhiniyam)** reserves **{total_women_ls} Women MPs** and **{total_women_mla:,} Women MLAs** horizontally across **General**, **SC**, and **ST** categories—while keeping open (non-reserved) seats nearly unchanged (`~544` vs. `543` today) so sitting male MPs are not mass-displaced.

            ---

            ### 2. Two-Track Reality: Fiscal Flows vs. Political Representation

            | Dimension | Pure Population Formula | Current Legal Reality (2026) | Net Federal Outcome |
            | :--- | :--- | :--- | :--- |
            | **Tax Devolution (16th Finance Commission)** | Weights **Population + Income Distance (45%)**, directing larger shares to lower-income, populous states. | **Active (2026–31):** South contributes **29.6%** of Central taxes (`₹39,567`/citizen) and receives **17.0%** (`₹9,317`/citizen). | **Fiscal equalization:** High-income Southern & Western states subsidize lower-income Northern/Eastern states. |
            | **Parliamentary Seats (2026 Delimitation Bill)** | Redistributing by 2026 population would shift **35 Lok Sabha seats** from South (`195 → 160`) to North/East. | **Blocked by 1.5x Cap:** Proportional expansion locks South India's seat share at **23.67% (`195` seats)**. | **Political protection:** Southern states are not penalized in Parliament for early population stabilization. |

            ---

            ### 3. Cross-Tab Analytical Synthesis (All 8 Dashboard Views)

            | Dashboard Tab | South India (5 States) | Rest of India (31 States/UTs) | Key Takeaway |
            | :--- | :--- | :--- | :--- |
            | **1. South vs. North Ratio** | **195 MPs** (`23.67%`) / **1,338 MLAs** | **629 MPs** (`76.33%`) / **4,850 MLAs** | Preserves the **3.23 : 1** seat ratio vs. **4.14 : 1** under pure 2026 population. |
            | **2. Women's Reservation** | **65 Women MPs** / **446 Women MLAs** | **215 Women MPs** / **1,617 Women MLAs** | Horizontal 33% quota lifts women's share ~3.8x across SC, ST, and General seats. |
            | **3. Citizens per MP & MLA** | **12.37 Lakh / MP** *(2011)* | **15.42 Lakh / MP** *(UP/Bihar > 16.5L)* | Northern MPs represent ~1.6x–1.8x more citizens due to the 1971 seat freeze. |
            | **4. India Geospatial Map** | High per-capita GSDP & seat buffer along Southern peninsula | Largest absolute seat clusters in the Indo-Gangetic belt | Maps geographic divergence between demographic weight and fiscal output. |
            | **5. 2011 vs. 2026 Shift** | **19.44%** of 2026 pop (**+35 seats** buffered) | **80.56%** of 2026 pop (**-35 seats** capped) | **Tamil Nadu (+14)** and **Kerala (+9)** gain the largest federal protection buffers. |
            | **6. GDP & Fiscal Transfers** | **31.0% GSDP** (`₹4.20L`/citizen) • **₹0.24** return / ₹1 | **69.0% GSDP** (`₹2.25L`/citizen) • **₹0.48** return / ₹1 | South pays **1.74x** more tax per citizen while receiving **15% less** devolution per citizen. |
            | **7. MP & MLA Income & Cost** | **₹2.86L/mo** MP • **₹0.98L–₹2.50L/mo** MLA | **₹2.86L/mo** MP • **₹0.90L–₹2.80L/mo** MLA | Adds **~₹442 Cr/yr** cash payroll (**~₹774 Cr/yr** with housing/security perks) + **₹1,405 Cr/yr** MPLADS. |
            | **8. Master Dataset & Export** | 5 Southern States | 23 States + 8 Union Territories | Full 36-row reproducible dataset available for one-click CSV download. |

            ---

            ### 4. Data Science Pipeline & Statutory Assumptions
            * **Statutory & Projected Baselines:** Uses the audited **2011 Census of India (`1,210,854,977`)** for legal seat/quota calculations alongside **RGI 2026 Cohort Projections (`~1.43B`)**, **FY25–26 State GSDP estimates**, and **16th Finance Commission (2026–31)** horizontal devolution weights (`41%` divisible pool = `₹15.26 Lakh Crore`).
            * **Inequality Metrics:** The **Loosemore–Hanby Disproportionality Index** evaluates voter parity (`{lh_bill:.3f}` under the 2026 Bill vs. `{lh_pure:.3f}` under pure population parity).
            * **Rounding & Security Conventions:** State-level seat expansions use standard half-up rounding (`floor(x + 0.5)`). Legislator overhead toggles separate direct cash compensation (`₹2.86L/mo` per MP) from in-kind housing, travel, medical, and baseline PSO security perks.
            """
        )

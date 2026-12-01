from pathlib import Path
import sys
import pandas as pd
import plotly.express as px
import streamlit as st
import yaml

# Ensure app/ is on sys.path for clean component imports on Streamlit Cloud
APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from components.choropleth_map import render_choropleth_tab
from components.demographic_shift import render_demographic_shift_tab
from components.executive_summary import render_executive_summary
from components.gdp_fiscal_transfer import render_gdp_fiscal_tab
from components.legislator_expenses import render_legislator_expenses_tab
from components.ui_chrome import render_enterprise_chrome
from delimitation.metrics import compute_regional_summary, loosemore_hanby_index
from delimitation.transforms import apply_delimitation_models

st.set_page_config(
    page_title="India Delimitation & Women's Reservation Analytics",
    page_icon="🏛️",
    layout="wide",
)


@st.cache_data
def load_base_data():
    root = APP_DIR.parent
    with open(root / "config" / "settings.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    df_raw = pd.read_csv(root / "data" / "raw" / "census_2011_seed.csv")
    return df_raw, config


df_raw, base_config = load_base_data()

# --- SIDEBAR: INTERACTIVE POLICY SIMULATOR ---
st.sidebar.header("⚙️ Legislative Policy Simulator")
multiplier = st.sidebar.slider(
    "Seat Expansion Multiplier (2026 Bill = 1.50x)",
    min_value=1.0,
    max_value=2.0,
    value=1.5,
    step=0.05,
)
womens_pct = st.sidebar.slider(
    "Women's Reservation Quota (%)",
    min_value=0,
    max_value=50,
    value=33,
    step=1,
)
selected_regions = st.sidebar.multiselect(
    "Filter Regions",
    options=sorted(df_raw["Region"].unique()),
    default=sorted(df_raw["Region"].unique()),
)

sim_config = {
    "legislation": {
        "proportional_multiplier": multiplier,
        "womens_quota_fraction": womens_pct / 100.0,
    },
    "regions": base_config["regions"],
}
df_full = apply_delimitation_models(df_raw, sim_config)
df_filtered = df_full[df_full["Region"].isin(selected_regions)]

# --- HEADER & TOP KPI METRICS ---
st.title("🏛️ India Delimitation & Women's Reservation Analytics")
st.caption(
    "Statutory Baseline: 2011 Census (1.21B) | Modeling: Constitution (132nd Amendment) "
    "& Delimitation (Second) Bill, 2026 + 106th Amendment"
)

c1, c2, c3, c4 = st.columns(4)
c1.metric(
    "Total Lok Sabha MPs",
    f"{df_full['Prop_2026_LS_MP'].sum():,}",
    f"+{df_full['Prop_2026_LS_MP'].sum() - df_full['Curr_LS_MP'].sum()} seats",
)
c2.metric(
    "Total State/UT MLAs",
    f"{df_full['Prop_2026_MLA'].sum():,}",
    f"+{df_full['Prop_2026_MLA'].sum() - df_full['Curr_MLA'].sum()} seats",
)
c3.metric(
    f"Women MPs ({womens_pct}% Quota)",
    f"{df_full['Women_LS_Total'].sum():,}",
    f"Includes {df_full['Women_LS_SC'].sum()} SC & {df_full['Women_LS_ST'].sum()} ST",
)
lh_bill = loosemore_hanby_index(df_full, "Prop_2026_LS_MP")
lh_pure = loosemore_hanby_index(df_full, "Pure_2011_Pop_LS_Seats")
c4.metric(
    "Disproportionality Index (LH)",
    f"{lh_bill:.3f}",
    f"Pure-Pop Model: {lh_pure:.3f}",
    delta_color="inverse",
)

st.divider()

# --- 8 ANALYTICAL TABS ---
tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs(
    [
        "🧭 South vs. North Ratio",
        "👩 Women's Reservation Breakdown",
        "⚖️ Citizens per MP & MLA",
        "🗺️ India Geospatial Map",
        "📊 2011 vs. 2026 Shift",
        "💰 GDP & Fiscal Transfers",
        "💵 MP & MLA Income & Cost",
        "📋 Master Dataset & Export",
    ]
)

with tab1:
    st.subheader("South India (5 States) vs. Rest of India Seat Share")
    reg_df = compute_regional_summary(df_full).reset_index()

    col_a, col_b = st.columns([1.2, 1])
    with col_a:
        melted = reg_df.melt(
            id_vars="Macro_Bloc",
            value_vars=[
                "Pop_Share_%",
                "Curr_Seat_Share_%",
                "Prop_2026_Seat_Share_%",
                "Pure_Pop_Seat_Share_%",
            ],
            var_name="Scenario",
            value_name="Share_Pct",
        )
        fig = px.bar(
            melted,
            x="Scenario",
            y="Share_Pct",
            color="Macro_Bloc",
            barmode="group",
            text_auto=True,
            title="Parliamentary Share (%) Across Delimitation Models",
            color_discrete_sequence=["#1f77b4", "#ff7f0e"],
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.dataframe(reg_df, use_container_width=True, hide_index=True)
        south_seats = int(
            reg_df.loc[reg_df["Macro_Bloc"] == "South India", "Prop_2026_LS_MP"].sum()
        )
        rest_seats = int(
            reg_df.loc[reg_df["Macro_Bloc"] == "Rest of India", "Prop_2026_LS_MP"].sum()
        )
        if south_seats > 0:
            st.info(
                f"**Rest-of-India to South Ratio:** **{rest_seats / south_seats:.2f} : 1** "
                f"({rest_seats} vs. {south_seats} seats)"
            )

with tab2:
    st.subheader(f"Horizontal {womens_pct}% Women's Quota Allocation (SC / ST / General)")
    top_states = df_filtered.sort_values("Women_LS_Total", ascending=False).head(15)
    fig_w = px.bar(
        top_states,
        x="State_UT",
        y=["Women_LS_Gen", "Women_LS_SC", "Women_LS_ST"],
        title="Top 15 States: Women Lok Sabha MPs by Horizontal Category",
        labels={"value": "Reserved Women Seats", "variable": "Category"},
    )
    st.plotly_chart(fig_w, use_container_width=True)

with tab3:
    st.subheader("Population Burden: Citizens Represented by 1 MP (2011 Census)")
    fig_pop = px.scatter(
        df_filtered[df_filtered["Type"] == "State"],
        x="Pop_2011",
        y="Pop_Per_MP_2026_Bill",
        size="Prop_2026_LS_MP",
        color="Macro_Bloc",
        hover_name="State_UT",
        title="State Population vs. Citizens per 1 MP (Post-2026 Bill Expansion)",
        labels={
            "Pop_2011": "2011 Census Population",
            "Pop_Per_MP_2026_Bill": "Citizens per 1 MP",
        },
    )
    st.plotly_chart(fig_pop, use_container_width=True)

with tab4:
    render_choropleth_tab(df_filtered)

with tab5:
    render_demographic_shift_tab(df_full, df_filtered)

with tab6:
    render_gdp_fiscal_tab(df_full, df_filtered)

with tab7:
    render_legislator_expenses_tab(df_full, df_filtered)

with tab8:
    st.subheader("Complete State & UT Analytical Table")
    st.dataframe(df_filtered, use_container_width=True, hide_index=True)
    csv_bytes = df_filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Processed Dataset (CSV)",
        data=csv_bytes,
        file_name="india_delimitation_2026_simulated.csv",
        mime="text/csv",
    )

st.divider()

st.caption(
    "⚠️ **Data Governance Disclaimer:** Statutory 2011 Census populations (1.21B), current MP/MLA seats (543 / 4,123), "
    "and Lok Sabha MP cash pay (₹2.86L/mo) reflect official records. 2026 population figures, State GSDP, Central tax "
    "contribution shares (subject to corporate HQ attribution), 16th FC devolution estimates, and in-kind security/housing "
    "perks are analytical projections modeled for research and educational simulation."
)

render_executive_summary(df_full, womens_pct, lh_bill, lh_pure)

render_enterprise_chrome()

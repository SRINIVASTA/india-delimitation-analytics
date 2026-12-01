import pandas as pd
import plotly.express as px
import streamlit as st

# Exact Centroid Coordinates (Lat, Lon) for all 36 Indian States & Union Territories
INDIA_STATE_COORDS = {
    "Uttar Pradesh": (26.85, 80.91),
    "Maharashtra": (19.75, 75.71),
    "Bihar": (25.09, 85.31),
    "West Bengal": (22.98, 87.85),
    "Madhya Pradesh": (22.97, 78.65),
    "Tamil Nadu": (11.12, 78.65),
    "Rajasthan": (27.02, 74.21),
    "Karnataka": (15.31, 75.71),
    "Gujarat": (22.25, 71.19),
    "Andhra Pradesh": (15.91, 79.74),
    "Odisha": (20.95, 85.09),
    "Telangana": (18.11, 79.01),
    "Kerala": (10.85, 76.27),
    "Jharkhand": (23.61, 85.27),
    "Assam": (26.20, 92.93),
    "Punjab": (31.14, 75.34),
    "Chhattisgarh": (21.27, 81.86),
    "Haryana": (29.05, 76.08),
    "Delhi": (28.70, 77.10),
    "Jammu & Kashmir": (33.77, 76.57),
    "Uttarakhand": (30.06, 79.01),
    "Himachal Pradesh": (31.10, 77.17),
    "Tripura": (23.94, 91.98),
    "Meghalaya": (25.46, 91.36),
    "Manipur": (24.66, 93.90),
    "Nagaland": (26.15, 94.56),
    "Goa": (15.29, 74.12),
    "Arunachal Pradesh": (28.21, 94.72),
    "Puducherry": (11.94, 79.80),
    "Mizoram": (23.16, 92.93),
    "Chandigarh": (30.73, 76.77),
    "Sikkim": (27.53, 88.51),
    "Dadra & Nagar Haveli and Daman & Diu": (20.18, 73.01),
    "Andaman & Nicobar Islands": (11.74, 92.65),
    "Ladakh": (34.15, 77.57),
    "Lakshadweep": (10.56, 72.64),
}


def render_choropleth_tab(df_filtered: pd.DataFrame) -> None:
    """Renders an interactive India Geospatial Map using built-in Plotly cartography (zero external URLs)."""
    st.subheader("Geospatial Distribution Across Indian States & Union Territories")

    metric_options = {
        "Proposed 2026 Bill Lok Sabha Seats": "Prop_2026_LS_MP",
        "Reserved Women Lok Sabha MPs (33%)": "Women_LS_Total",
        "Citizens Represented per 1 MP (2026 Bill)": "Pop_Per_MP_2026_Bill",
        "Seat Advantage: 2026 Bill vs. Pure 2011 Pop": "Seat_Delta_Bill_vs_PurePop",
        "Proposed 2026 State Assembly (MLA) Seats": "Prop_2026_MLA",
    }

    selected_label = st.selectbox(
        "Select Map Metric to Visualize",
        options=list(metric_options.keys()),
        key="choropleth_metric_selector",
    )
    selected_col = metric_options[selected_label]

    plot_df = df_filtered.copy()
    plot_df["Lat"] = plot_df["State_UT"].map(lambda s: INDIA_STATE_COORDS.get(s, (22.0, 79.0))[0])
    plot_df["Lon"] = plot_df["State_UT"].map(lambda s: INDIA_STATE_COORDS.get(s, (22.0, 79.0))[1])
    plot_df["Marker_Size"] = plot_df[selected_col].abs().clip(lower=1)

    is_diverging = selected_col == "Seat_Delta_Bill_vs_PurePop"

    fig_map = px.scatter_geo(
        plot_df,
        lat="Lat",
        lon="Lon",
        color=selected_col,
        size="Marker_Size",
        size_max=38,
        color_continuous_scale="RdBu" if is_diverging else "Blues",
        color_continuous_midpoint=0 if is_diverging else None,
        hover_name="State_UT",
        hover_data={
            "Lat": False,
            "Lon": False,
            "Marker_Size": False,
            "Pop_2011": ":,",
            "Curr_LS_MP": True,
            "Prop_2026_LS_MP": True,
            "Women_LS_Total": True,
            "Pop_Per_MP_2026_Bill": ":,",
        },
        title=f"India Geospatial Distribution: {selected_label}",
    )

    fig_map.update_geos(
        scope="asia",
        center={"lat": 22.5, "lon": 82.0},
        projection_scale=4.2,
        showland=True,
        landcolor="#F8FAFC",
        showcountries=True,
        countrycolor="#94A3B8",
        showcoastlines=True,
        coastlinecolor="#94A3B8",
    )
    fig_map.update_layout(margin={"r": 0, "t": 45, "l": 0, "b": 0}, height=620)
    st.plotly_chart(fig_map, use_container_width=True)

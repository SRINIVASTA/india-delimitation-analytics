import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import requests
import streamlit as st

INDIA_GEOJSON_URL = "/".join(
    [
        "https://githubusercontent.com",
        "jbrobst",
        "56c13bbbf9d97d187fea01ca62ea5112",
        "raw",
        "e388c4cae20aa53cb5090210a42ebb9b765c0a36",
        "india_states.geojson",
    ]
)


@st.cache_data(ttl=86400)
def load_india_geojson() -> dict:
    """Loads India GeoJSON locally from data/raw/ first, falling back to GitHub Gist."""
    repo_root = Path(__file__).resolve().parent.parent.parent
    local_path = repo_root / "data" / "raw" / "india_states.geojson"
    if local_path.exists():
        with open(local_path, "r", encoding="utf-8") as f:
            return json.load(f)

    resp = requests.get(INDIA_GEOJSON_URL, timeout=15)
    resp.raise_for_status()
    return resp.json()


def normalize_state_for_geojson(state_name: str) -> str:
    """Aligns dataset State/UT names with GeoJSON properties.ST_NM labels."""
    mapping = {
        "Andaman & Nicobar Islands": "Andaman & Nicobar",
        "Dadra & Nagar Haveli and Daman & Diu": "Dadra and Nagar Haveli and Daman and Diu",
    }
    return mapping.get(state_name, state_name)


def render_choropleth_tab(df_filtered: pd.DataFrame) -> None:
    """Renders the interactive India State & UT Choropleth Map tab."""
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
    plot_df["Geo_State_Name"] = plot_df["State_UT"].apply(normalize_state_for_geojson)

    try:
        india_geojson = load_india_geojson()
        is_diverging = selected_col == "Seat_Delta_Bill_vs_PurePop"

        fig_map = px.choropleth(
            plot_df,
            geojson=india_geojson,
            featureidkey="properties.ST_NM",
            locations="Geo_State_Name",
            color=selected_col,
            color_continuous_scale="RdBu" if is_diverging else "Blues",
            color_continuous_midpoint=0 if is_diverging else None,
            hover_name="State_UT",
            hover_data={
                "Geo_State_Name": False,
                "Pop_2011": ":,",
                "Curr_LS_MP": True,
                "Prop_2026_LS_MP": True,
                "Women_LS_Total": True,
                "Pop_Per_MP_2026_Bill": ":,",
            },
            title=f"India State-Wise Map: {selected_label}",
        )
        fig_map.update_geos(fitbounds="locations", visible=False)
        fig_map.update_layout(margin={"r": 0, "t": 40, "l": 0, "b": 0}, height=620)
        st.plotly_chart(fig_map, use_container_width=True)

    except Exception as exc:
        st.warning(f"Unable to render India GeoJSON boundaries: {exc}")

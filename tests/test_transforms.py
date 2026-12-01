from pathlib import Path
import sys
import pandas as pd
import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
APP_DIR = REPO_ROOT / "app"
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from components.choropleth_map import INDIA_STATE_COORDS
from components.legislator_expenses import (
    MP_TOTAL_ANNUAL_LAKH,
    STATE_MLA_MONTHLY_LAKH,
)
from delimitation.metrics import compute_regional_summary, loosemore_hanby_index
from delimitation.schema import validate_raw_dataset
from delimitation.transforms import apply_delimitation_models

SAMPLE_CONFIG = {
    "legislation": {"proportional_multiplier": 1.5, "womens_quota_fraction": 1 / 3},
    "regions": {"south_india": ["Tamil Nadu", "Andhra Pradesh"]},
}


def test_horizontal_womens_quota_conservation():
    df = pd.DataFrame(
        [
            {
                "State_UT": "Tamil Nadu",
                "Type": "State",
                "Region": "South",
                "Pop_2011": 72147030,
                "Pop_2026_Proj": 79020000,
                "SC_Pct": 20.0,
                "ST_Pct": 1.1,
                "Curr_LS_MP": 39,
                "Curr_MLA": 234,
            },
            {
                "State_UT": "Andhra Pradesh",
                "Type": "State",
                "Region": "South",
                "Pop_2011": 49577103,
                "Pop_2026_Proj": 53740000,
                "SC_Pct": 17.1,
                "ST_Pct": 5.5,
                "Curr_LS_MP": 25,
                "Curr_MLA": 175,
            },
        ]
    )
    res = apply_delimitation_models(df, SAMPLE_CONFIG)

    assert (
        res["Women_LS_SC"] + res["Women_LS_ST"] + res["Women_LS_Gen"]
        == res["Women_LS_Total"]
    ).all()
    assert (
        res["Prop_LS_SC_Seats"] + res["Prop_LS_ST_Seats"] + res["Prop_LS_Gen_Seats"]
        == res["Prop_2026_LS_MP"]
    ).all()


def test_full_seed_dataset_schema_demographics_and_fiscal_integrity():
    with open(REPO_ROOT / "config" / "settings.yaml", "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    df_raw = pd.read_csv(REPO_ROOT / "data" / "raw" / "census_2011_seed.csv")

    # 1. Verify statutory 2011 Census & ECI baseline
    validate_raw_dataset(
        df_raw,
        expected_pop=config["project"]["expected_total_population"],
        expected_ls=config["project"]["expected_current_ls_seats"],
    )
    assert df_raw["Curr_MLA"].sum() == config["project"]["expected_current_mla_seats"]

    # 2. Verify 2026 projected population column
    assert "Pop_2026_Proj" in df_raw.columns
    assert (df_raw["Pop_2026_Proj"] > df_raw["Pop_2011"]).all()

    # 3. Verify Economic & 16th Finance Commission fiscal columns (Tab 6)
    fiscal_cols = {
        "GSDP_Lakh_Cr",
        "GSDP_Growth_Pct",
        "Central_Tax_Contrib_Pct",
        "FC16_Devolution_Pct",
    }
    assert fiscal_cols.issubset(set(df_raw.columns))
    assert (df_raw["GSDP_Lakh_Cr"] > 0).all()
    assert df_raw["Central_Tax_Contrib_Pct"].sum() == pytest.approx(100.0, abs=0.5)
    assert df_raw["FC16_Devolution_Pct"].sum() == pytest.approx(100.0, abs=0.2)

    # 4. Verify core legislative transformations & regional summary
    df_out = apply_delimitation_models(df_raw, config)
    assert df_out["Prop_2026_LS_MP"].sum() == 824
    assert df_out["Prop_2026_MLA"].sum() == 6188
    assert df_out["Women_LS_Total"].sum() == 280

    reg_summary = compute_regional_summary(df_out)
    assert set(reg_summary.index) == {"South India", "Rest of India"}

    lh_score = loosemore_hanby_index(df_out, "Prop_2026_LS_MP")
    assert 0.0 < lh_score < 1.0


def test_geospatial_and_legislator_expense_mappings():
    df_raw = pd.read_csv(REPO_ROOT / "data" / "raw" / "census_2011_seed.csv")

    # Verify all 36 States/UTs have valid lat/lon coordinates in Tab 4 map component
    missing_coords = set(df_raw["State_UT"]) - set(INDIA_STATE_COORDS.keys())
    assert not missing_coords, f"Missing map coordinates for: {missing_coords}"

    # Verify every State/UT with an Assembly has a valid MLA salary entry in Tab 7
    states_with_mla = set(df_raw.loc[df_raw["Curr_MLA"] > 0, "State_UT"])
    missing_mla_pay = states_with_mla - set(STATE_MLA_MONTHLY_LAKH.keys())
    assert not missing_mla_pay, f"Missing MLA salary mapping for: {missing_mla_pay}"

    # Verify uniform Lok Sabha MP annual package (₹2.86L/mo * 12 = ₹34.32L/yr)
    assert MP_TOTAL_ANNUAL_LAKH == pytest.approx(34.32, abs=0.01)

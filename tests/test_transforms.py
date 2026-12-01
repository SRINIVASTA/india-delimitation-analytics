import pandas as pd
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

import argparse
import logging
from pathlib import Path
import pandas as pd
import yaml

from delimitation.metrics import compute_regional_summary, loosemore_hanby_index
from delimitation.schema import validate_raw_dataset
from delimitation.transforms import apply_delimitation_models

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s"
)


def main():
    parser = argparse.ArgumentParser(
        description="Run India Delimitation Data Science Pipeline"
    )
    parser.add_argument(
        "--config", type=str, default="config/settings.yaml", help="Path to YAML config"
    )
    parser.add_argument(
        "--input",
        type=str,
        default="data/raw/census_2011_seed.csv",
        help="Path to seed CSV",
    )
    parser.add_argument(
        "--output", type=str, default="data/processed/", help="Output directory"
    )
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    logging.info("Loading and validating raw 2011 Census dataset...")
    df_raw = pd.read_csv(args.input)
    validate_raw_dataset(
        df_raw,
        expected_pop=config["project"]["expected_total_population"],
        expected_ls=config["project"]["expected_current_ls_seats"],
    )

    logging.info("Applying 2026 Delimitation & 33% Women's Reservation transformations...")
    df_processed = apply_delimitation_models(df_raw, config)
    regional_df = compute_regional_summary(df_processed)

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    df_processed.to_csv(out_dir / "delimitation_2026_master.csv", index=False)
    df_processed.to_parquet(out_dir / "delimitation_2026_master.parquet", index=False)
    regional_df.to_csv(out_dir / "regional_north_south_summary.csv")

    lh_score = loosemore_hanby_index(df_processed, "Prop_2026_LS_MP")
    logging.info(
        f"Pipeline complete. Loosemore-Hanby Disproportionality Index: {lh_score:.4f}"
    )
    logging.info(f"Outputs saved to {out_dir.resolve()}")


if __name__ == "__main__":
    main()

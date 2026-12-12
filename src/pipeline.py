'''Run a simple ETL pipeline that summarizes airport data by country.'''
import time
from pathlib import Path

import pandas as pd

KEEP_TYPES = {"large_airport", "medium_airport", "small_airport"}


def extract(airports_path, countries_path):
    """Read both CSVs as strings. use keep_default_na=False to prevent Namibia's code 'NA' from being treated as missing."""
    airports = pd.read_csv(airports_path, dtype=str, keep_default_na=False)
    countries = pd.read_csv(countries_path, dtype=str, keep_default_na=False)
    return airports, countries


def clean_airports(airports):
    """Remove duplicates, reject rows with no country, keep only airports (no heliports), and fix types."""
    df = airports.drop_duplicates(subset="ident")
    df = df[df["iso_country"].str.strip() != ""]          # rejected: no country
    df = df[df["type"].isin(KEEP_TYPES)].copy()           # filter by type
    df["elevation_ft"] = pd.to_numeric(df["elevation_ft"], errors="coerce")
    return df


def add_country_names(airports, countries):
    """Join airports to countries on the ISO country code."""
    lookup = countries[["code", "name"]].rename(
        columns={"code": "iso_country", "name": "country_name"}
    )
    return airports.merge(lookup, on="iso_country", how="inner")


def summarize(airports):
    """Calculate airport count and average elevation per country."""
    summary = (
        airports.groupby(["iso_country", "country_name"])
        .agg(airport_count=("ident", "count"),
             avg_elevation_ft=("elevation_ft", "mean"))
        .round(1)
        .reset_index()
        .sort_values(["airport_count", "iso_country"], ascending=[False, True])
    )
    return summary


def load(summary, output_dir):
    """Write the summary CSV to the output directory and return the file path."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "airport_summary.csv"
    summary.to_csv(out_path, index=False)
    return out_path


def run(airports_path, countries_path, output_dir):
    """Run each part of the pipeline and print simple run metrics."""
    start = time.time()
    airports, countries = extract(airports_path, countries_path)
    cleaned = clean_airports(airports)
    summary = summarize(add_country_names(cleaned, countries))
    out_path = load(summary, output_dir)
    print(f"rows read={len(airports)} rows rejected by cleaning={len(airports) - len(cleaned)} "
          f"rows written to summary={len(summary)} seconds={time.time() - start:.2f}")
    return out_path


if __name__ == "__main__":
    run("data/sample_airports.csv", "data/sample_countries.csv", "output")
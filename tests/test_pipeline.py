from pathlib import Path

import pandas as pd

from src.pipeline import (extract, clean_airports, add_country_names,
                          summarize, load, run)

DATA = Path(__file__).parent.parent / "data"
AIRPORTS = DATA / "sample_airports.csv"
COUNTRIES = DATA / "sample_countries.csv"


def test_extract():
    # Sample has 7 airport rows and 3 countries
    airports, countries = extract(AIRPORTS, COUNTRIES)
    assert len(airports) == 7
    assert len(countries) == 3
    assert {"ident", "type", "iso_country", "elevation_ft"} <= set(airports.columns)


def test_clean_airports_dupes_and_filters():
    # Duplicate KBBB counted once; heliport KCCC removed
    airports, _ = extract(AIRPORTS, COUNTRIES)
    cleaned = clean_airports(airports)
    assert sorted(cleaned["ident"]) == ["CYAA", "KAAA", "KBBB", "NAAA"]


def test_summarize():
    # US has 2 airports with elevations 100 and 300 -> average 200.0
    airports, countries = extract(AIRPORTS, COUNTRIES)
    summary = summarize(add_country_names(clean_airports(airports), countries))
    us = summary[summary["iso_country"] == "US"].iloc[0]
    assert us["airport_count"] == 2
    assert us["avg_elevation_ft"] == 200.0


def test_clean_airports_missing_wrong_values():
    # XXXX has no country -> rejected. CYAA has blank elevation -> kept as NaN.
    airports, _ = extract(AIRPORTS, COUNTRIES)
    cleaned = clean_airports(airports)
    assert "XXXX" not in set(cleaned["ident"])
    assert pd.isna(cleaned.loc[cleaned["ident"] == "CYAA", "elevation_ft"].iloc[0])


def test_add_country_names():
    # Namibia's code is the string "NA"; it must survive extraction and join
    airports, countries = extract(AIRPORTS, COUNTRIES)
    joined = add_country_names(clean_airports(airports), countries)
    assert "Namibia" in set(joined["country_name"])


def test_load(tmp_path):
    summary = pd.DataFrame({"iso_country": ["US"], "country_name": ["United States"],
                            "airport_count": [2], "avg_elevation_ft": [200.0]})
    out = load(summary, tmp_path)
    saved = pd.read_csv(out)
    assert list(saved.columns) == ["iso_country", "country_name",
                                   "airport_count", "avg_elevation_ft"]
    assert saved.loc[0, "airport_count"] == 2


def test_run(tmp_path):
    out = run(AIRPORTS, COUNTRIES, tmp_path)
    saved = pd.read_csv(out, keep_default_na=False)
    assert list(saved["iso_country"]) == ["US", "CA", "NA"]
    assert list(saved["airport_count"]) == [2, 1, 1]
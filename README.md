# DS2022-DataProject1

A containerized ETL pipeline that reads the OurAirports airport and country
CSV files, cleans and joins them, and saves a summary of airport counts and
average elevation per country that is written to an output folder.

## Data source

[OurAirports](https://ourairports.com/data/) (`airports.csv` and
`countries.csv`), released into the public domain. This repository includes a
small hand-made sample in `data/` that follows the same column names as the
real files, so the pipeline runs without downloading anything. The sample
deliberately contains a duplicate row, a heliport, a missing elevation, a
missing country code, and Namibia (country code `NA`) to exercise each
transformation.

## What the pipeline does

1. **Extract** (`extract`): reads `airports.csv` and `countries.csv` as text.
   Missing-value detection is turned off so Namibia's country code `NA` is
   not treated as a missing value and replaced.
2. **Transform**
   - `clean_airports`: removes duplicate airports (by the `ident` column), 
   rejects rows with no country code, keeps only large, medium, and small 
   airports (drops non-standard airports), and converts elevation to a number
   (blank values become missing).
   - `add_country_names`: joins airports to countries on the ISO country code.
   - `summarize`: counts airports and averages elevation per country.
3. **Load** (`load`): writes `airport_summary.csv` to the output directory.

Each run prints metrics: rows read, rows rejected by cleaning, rows written,
and elapsed seconds.

## Architecture

![Architecture diagram](assets/architecture.png)

The input and output directories are mounted into the container, and the dashed
box encloses all the code that runs inside the container.

## Requirements

Docker. No Python packages need to be installed on the host.

## Build, run, and test

All commands run from the repository root.

Build the image:

```bash
docker build -t airports-etl .
```

Run the full pipeline on the sample data. The `output/` folder on your machine
is mounted into the container, so the result remains after the container exits:

```bash
docker run --rm \
    -v "$(pwd)/data:/app/data:ro" \
    -v "$(pwd)/output:/app/output" \
    airports-etl
```
(On Windows PowerShell, use `${PWD}` in place of `$(pwd)`, and put the command all on one line.)

Run the automated tests inside the container. The command returns a non-zero
exit status if any test fails:

```bash
docker run --rm airports-etl python -m pytest -v
```

## Output

The result is saved to `output/airport_summary.csv` on the host. For the
included sample data, the expected results are:

```
iso_country,country_name,airport_count,avg_elevation_ft
US,United States,2,200.0
CA,Canada,1,
NA,Namibia,1,1000.0
```

Canada's average elevation is blank because its only airport has no elevation
recorded. Missing elevations are ignored when averaging.

## Tests

Seven tests in `tests/test_pipeline.py` use the sample files in `data/`:

| Test | What it verifies |
|---|---|
| `test_extract` | Expected row counts and columns are read |
| `test_clean_airports_dupes_and_filters` | Duplicates removed and heliport filtered out |
| `test_summarize` | US count is 2 and average elevation is 200.0 |
| `test_clean_airports_missing_wrong_values` | Row with no country is rejected; missing elevation is kept as missing |
| `test_add_country_names` | The `NA` country code survives and joins to Namibia |
| `test_load` | Saved file has the expected columns and values |
| `test_run` | Full pipeline on the sample produces the expected final output |


## Credits and license

Data: [OurAirports](https://ourairports.com/data/) (public domain).
Code is released under the MIT License (see `LICENSE`).
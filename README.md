# USGS National Produced Waters Geochemical Database v3

Formatted extracts from the files you added at the workspace root:

| Raw file | Contents |
|----------|----------|
| `64fa1e71d34ed30c2054ea11.xlsx` | Full geochemistry table (~113k samples, 209 fields) |
| `USGS_NPWGDv3_data_dictionary.xlsx` | Field names and descriptions |
| `USGS_NPWGDv3_metadata.xml` | FGDC metadata |
| `USGS_NPWGDv3_shape.zip` | Point shapefile (same sample IDs) |

## Regenerate formatted files

```bash
cd usgs-npwgd
uv sync
uv run python scripts/format_npwgd.py
```

## DuckDB (`formatted/npwgd.duckdb`)

After formatting, geochemistry lives in a single DuckDB file. Query from Python or the CLI:

```bash
# Build / refresh database only (if CSV/Parquet already exist)
uv run python scripts/load_duckdb.py

# Include full 209-column Excel table as ``samples`` (slow)
uv run python scripts/load_duckdb.py --full
```

```bash
duckdb formatted/npwgd.duckdb -c "SELECT state, count(*), avg(PH) FROM mid_atlantic GROUP BY 1"
```

**Tables / views**

| Name | Description |
|------|-------------|
| `samples_chemistry` | 73k rows, major ions + location (Parquet source) |
| `samples_complete` | Same with complete analyte set |
| `samples` | Full workbook (only with `--full`) |
| `locations` | All sample coordinates |
| `water_chemistry_mid_atlantic` | Tutorial schema, Mid-Atlantic |
| `water_chemistry_tutorial` | Tutorial schema, 500-sample national subset |
| `water_chemistry` | View → Mid-Atlantic tutorial table |
| `mid_atlantic` | Raw NPWGD columns, Mid-Atlantic states |
| `data_dictionary` | Field definitions |

## Formatted outputs (`formatted/`)

| File | Use |
|------|-----|
| `data_dictionary.csv` | Column lookup for any tutorial |
| `samples_tutorial.csv` | 500-sample stratified subset (fast demos) |
| `samples_mid_atlantic.csv` | PA/NY/NJ/DE/MD subset |
| `samples_complete_chemistry.parquet` | All samples with pH + major ions + location |
| `locations.csv` | ID, coordinates, state, play type |
| `samples_mid_atlantic.geojson` | GIS-ready Mid-Atlantic points |

Units: major ions and TDS are **mg/L** (per USGS v3 documentation).

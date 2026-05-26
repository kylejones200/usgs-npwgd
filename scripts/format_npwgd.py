#!/usr/bin/env python3
"""Format USGS NPWGD v3 raw files into tutorial-ready CSV/Parquet/GeoJSON."""

from __future__ import annotations

import logging
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
log = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = Path(__file__).resolve().parents[1] / "raw"
OUT = Path(__file__).resolve().parents[1] / "formatted"

WORKBOOK = ROOT / "64fa1e71d34ed30c2054ea11.xlsx"
DICT_XLSX = ROOT / "USGS_NPWGDv3_data_dictionary.xlsx"
SHAPE_ZIP = ROOT / "USGS_NPWGDv3_shape.zip"

CHEM_COLS = [
    "IDUSGS",
    "IDORIG",
    "LATITUDE",
    "LONGITUDE",
    "STATE",
    "STATEFIP",
    "COUNTY",
    "COUNTYFIP",
    "BASIN",
    "FORMSIMPLE",
    "PLAYTYPE",
    "WELLTYPE",
    "FIELD",
    "TDS",
    "TDSCALC",
    "PH",
    "PHT",
    "TEMP",
    "ALKALINITY",
    "HCO3",
    "CO3",
    "Ca",
    "Mg",
    "Na",
    "K",
    "Cl",
    "SO4",
    "Li",
    "B",
    "Sr",
    "Ba",
    "Mn",
    "Pb",
    "As",
    "U",
    "DATEANALYS",
    "API",
]

MID_ATLANTIC = ["Pennsylvania", "New York", "New Jersey", "Delaware", "Maryland"]
COMPLETE_SUBSET = ["PH", "Ca", "Mg", "Cl", "HCO3", "LATITUDE", "LONGITUDE", "TDS"]


def ensure_raw_links() -> None:
    """Document raw file locations (files stay at workspace root)."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    readme = RAW_DIR / "README.txt"
    readme.write_text(
        "Raw USGS files are at the workspace root:\n"
        f"  - {WORKBOOK.name}\n"
        f"  - {DICT_XLSX.name}\n"
        f"  - {SHAPE_ZIP.name}\n"
        f"  - USGS_NPWGDv3_metadata.xml\n"
    )


def export_data_dictionary() -> None:
    df = pd.read_excel(DICT_XLSX, sheet_name=0)
    df = df.rename(
        columns={
            "Name": "field_name",
            "Data Type": "data_type",
            "Description": "description",
        }
    )
    out = OUT / "data_dictionary.csv"
    df.to_csv(out, index=False)
    log.info("Wrote %s (%d fields)", out.name, len(df))


def load_chemistry() -> pd.DataFrame:
    log.info("Loading geochemistry workbook (this may take ~1 min)...")
    usecols = [c for c in CHEM_COLS if c in pd.read_excel(WORKBOOK, nrows=0).columns]
    df = pd.read_excel(WORKBOOK, usecols=usecols)
    df["IDUSGS"] = df["IDUSGS"].astype(int)
    null_codes = (-9999, -9999.0, -999.9)
    for col in ("LATITUDE", "LONGITUDE", "PH", "TDS", "Ca", "Mg", "Na", "K", "Cl", "SO4", "HCO3"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            df.loc[df[col].isin(null_codes), col] = np.nan
    return df


def to_tutorial_schema(df: pd.DataFrame) -> pd.DataFrame:
    """Map NPWGD columns to course tutorial naming (mg/L, decimal degrees)."""
    n = len(df)
    pb = pd.to_numeric(df["Pb"], errors="coerce") * 1000 if "Pb" in df.columns else pd.Series([pd.NA] * n)
    as_ = pd.to_numeric(df["As"], errors="coerce") * 1000 if "As" in df.columns else pd.Series([pd.NA] * n)
    out = pd.DataFrame(
        {
            "site_id": df["IDUSGS"].astype(int).astype(str),
            "latitude": df["LATITUDE"],
            "longitude": df["LONGITUDE"],
            "state": df["STATE"] if "STATE" in df.columns else pd.NA,
            "county": df["COUNTY"] if "COUNTY" in df.columns else pd.NA,
            "basin": df["BASIN"] if "BASIN" in df.columns else pd.NA,
            "play_type": df["PLAYTYPE"] if "PLAYTYPE" in df.columns else pd.NA,
            "pH": df["PH"],
            "TDS_mg_L": df["TDS"],
            "Ca_mg_L": df["Ca"],
            "Mg_mg_L": df["Mg"],
            "Na_mg_L": df["Na"],
            "K_mg_L": df["K"] if "K" in df.columns else pd.NA,
            "Cl_mg_L": df["Cl"],
            "SO4_mg_L": df["SO4"] if "SO4" in df.columns else pd.NA,
            "HCO3_mg_L": df["HCO3"],
            "Pb_ug_L": pb,
            "As_ug_L": as_,
        }
    )
    return out.dropna(subset=["pH", "Ca_mg_L", "Mg_mg_L", "Cl_mg_L", "HCO3_mg_L"])


def write_chemistry_tables(df: pd.DataFrame) -> pd.DataFrame:
    complete = df.dropna(subset=[c for c in COMPLETE_SUBSET if c in df.columns])
    complete.to_parquet(OUT / "samples_complete_chemistry.parquet", index=False)
    log.info("Wrote samples_complete_chemistry.parquet (%d rows)", len(complete))

    mid = df[df["STATE"].isin(MID_ATLANTIC)].copy()
    mid.to_csv(OUT / "samples_mid_atlantic.csv", index=False)
    log.info("Wrote samples_mid_atlantic.csv (%d rows)", len(mid))

    tutorial = (
        complete.groupby("STATE", group_keys=False)
        .apply(lambda g: g.sample(n=min(25, len(g)), random_state=42), include_groups=False)
        .reset_index(drop=True)
    )
    if len(tutorial) < 500:
        extra = complete.sample(n=min(500 - len(tutorial), len(complete)), random_state=42)
        tutorial = pd.concat([tutorial, extra], ignore_index=True).drop_duplicates(subset=["IDUSGS"])
    tutorial = tutorial.head(500).copy()
    tutorial.to_csv(OUT / "samples_tutorial.csv", index=False)
    log.info("Wrote samples_tutorial.csv (%d rows)", len(tutorial))

    tutorial_schema = to_tutorial_schema(tutorial)
    tutorial_schema.to_csv(OUT / "water_chemistry_tutorial.csv", index=False)
    log.info("Wrote water_chemistry_tutorial.csv (%d rows)", len(tutorial_schema))

    mid_schema = to_tutorial_schema(mid.dropna(subset=["PH", "Ca", "Cl", "HCO3"]))
    mid_schema.to_csv(OUT / "water_chemistry_mid_atlantic.csv", index=False)
    log.info("Wrote water_chemistry_mid_atlantic.csv (%d rows)", len(mid_schema))

    loc_cols = ["IDUSGS", "LATITUDE", "LONGITUDE", "STATE", "COUNTY", "BASIN", "PLAYTYPE", "TDS", "PH"]
    locations = df.dropna(subset=["LATITUDE", "LONGITUDE"])[
        [c for c in loc_cols if c in df.columns]
    ]
    locations.to_csv(OUT / "locations.csv", index=False)
    log.info("Wrote locations.csv (%d rows)", len(locations))

    pa_loc = locations[locations["STATE"] == "Pennsylvania"].dropna(subset=["TDS"])
    pa_loc.to_csv(OUT / "locations_pennsylvania.csv", index=False)
    log.info("Wrote locations_pennsylvania.csv (%d rows)", len(pa_loc))

    return mid


def extract_shape_mid_atlantic(mid_ids: set[int]) -> None:
    shape_dir = RAW_DIR / "shape"
    if not (shape_dir / "USGS_NPWGDv3_shape.shp").exists():
        log.info("Extracting shapefile from zip...")
        with zipfile.ZipFile(SHAPE_ZIP) as zf:
            zf.extractall(RAW_DIR)
        extracted = RAW_DIR / "USGS_NPWGDv3_shape"
        if extracted.is_dir():
            shape_dir = extracted

    log.info("Reading shapefile (large; filtering to Mid-Atlantic IDs)...")
    gdf = gpd.read_file(shape_dir / "USGS_NPWGDv3_shape.shp")
    gdf["IDUSGS"] = gdf["IDUSGS"].astype(int)
    sub = gdf[gdf["IDUSGS"].isin(mid_ids)].copy()
    sub = sub.to_crs("EPSG:4326")
    keep = ["IDUSGS", "STATE", "COUNTY", "PLAYTYPE", "TDS", "PH", "geometry"]
    keep = [c for c in keep if c in sub.columns]
    sub[keep].to_file(OUT / "samples_mid_atlantic.geojson", driver="GeoJSON")
    log.info("Wrote samples_mid_atlantic.geojson (%d features)", len(sub))


def main() -> None:
    if not WORKBOOK.exists():
        raise FileNotFoundError(f"Missing workbook: {WORKBOOK}")
    OUT.mkdir(parents=True, exist_ok=True)
    ensure_raw_links()
    export_data_dictionary()
    df = load_chemistry()
    mid = write_chemistry_tables(df)
    mid_ids = set(mid["IDUSGS"].astype(int))
    if SHAPE_ZIP.exists():
        extract_shape_mid_atlantic(mid_ids)
    else:
        log.warning("Shape zip not found; skipping GeoJSON export")
    import sys

    sys.path.insert(0, str(Path(__file__).parent))
    from load_duckdb import build_duckdb

    build_duckdb(include_full=False)
    log.info("Done. Formatted files + DuckDB in %s", OUT)


if __name__ == "__main__":
    main()

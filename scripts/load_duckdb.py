#!/usr/bin/env python3
"""Load formatted NPWGD files into DuckDB for SQL access."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

import duckdb
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
log = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parents[1] / "formatted"
DB_PATH = OUT / "npwgd.duckdb"
WORKBOOK = ROOT / "64fa1e71d34ed30c2054ea11.xlsx"

MID_ATLANTIC_STATES = (
    "Pennsylvania",
    "New York",
    "New Jersey",
    "Delaware",
    "Maryland",
)


def build_duckdb(include_full: bool = False) -> Path:
    """Create or replace tables in ``npwgd.duckdb``.

    Args:
        include_full: If True, load all 209 columns from the Excel workbook
            into table ``samples`` (slow, ~1 min).

    Returns:
        Path to the DuckDB database file.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    con = duckdb.connect(str(DB_PATH))

    dict_csv = OUT / "data_dictionary.csv"
    if dict_csv.exists():
        con.execute(
            f"""
            CREATE TABLE data_dictionary AS
            SELECT * FROM read_csv_auto('{dict_csv.as_posix()}')
            """
        )
        log.info("Loaded data_dictionary")

    parquet = OUT / "samples_complete_chemistry.parquet"
    if parquet.exists():
        con.execute(
            f"""
            CREATE TABLE samples_chemistry AS
            SELECT * FROM read_parquet('{parquet.as_posix()}')
            """
        )
        states = ", ".join(f"'{s}'" for s in MID_ATLANTIC_STATES)
        con.execute(
            f"""
            CREATE VIEW mid_atlantic AS
            SELECT * FROM samples_chemistry
            WHERE STATE IN ({states})
            """
        )
        con.execute(
            """
            CREATE VIEW samples_complete AS
            SELECT * FROM samples_chemistry
            WHERE PH IS NOT NULL
              AND Ca IS NOT NULL
              AND Mg IS NOT NULL
              AND Cl IS NOT NULL
              AND HCO3 IS NOT NULL
              AND LATITUDE IS NOT NULL
              AND LONGITUDE IS NOT NULL
              AND TDS IS NOT NULL
            """
        )
        log.info("Loaded samples_chemistry + views mid_atlantic, samples_complete")

    loc_csv = OUT / "locations.csv"
    if loc_csv.exists():
        con.execute(
            f"""
            CREATE TABLE locations AS
            SELECT * FROM read_csv_auto('{loc_csv.as_posix()}')
            """
        )
        log.info("Loaded locations (%d rows)", con.sql("SELECT count(*) FROM locations").fetchone()[0])

    pa_csv = OUT / "locations_pennsylvania.csv"
    if pa_csv.exists():
        con.execute(
            f"""
            CREATE TABLE locations_pennsylvania AS
            SELECT * FROM read_csv_auto('{pa_csv.as_posix()}')
            """
        )

    for name in ("water_chemistry_tutorial", "water_chemistry_mid_atlantic"):
        csv = OUT / f"{name}.csv"
        if csv.exists():
            con.execute(
                f"""
                CREATE TABLE {name} AS
                SELECT * FROM read_csv_auto('{csv.as_posix()}')
                """
            )
            log.info("Loaded %s", name)

    con.execute(
        """
        CREATE VIEW water_chemistry AS
        SELECT * FROM water_chemistry_mid_atlantic
        """
    )

    if include_full and WORKBOOK.exists():
        log.info("Loading full workbook into samples (all columns)...")
        df = pd.read_excel(WORKBOOK)
        null_codes = (-9999, -9999.0, -999.9)
        for col in df.select_dtypes(include="number").columns:
            df.loc[df[col].isin(null_codes), col] = pd.NA
        con.register("_samples_full", df)
        con.execute("CREATE TABLE samples AS SELECT * FROM _samples_full")
        con.unregister("_samples_full")
        log.info("Loaded samples (%d rows, %d columns)", len(df), len(df.columns))

    _write_schema_sql(con)
    if _table_exists(con, "samples_chemistry"):
        row_count = con.sql("SELECT count(*) FROM samples_chemistry").fetchone()[0]
    else:
        row_count = 0
    log.info("DuckDB ready: %s (%s chemistry rows)", DB_PATH.name, row_count)
    con.close()
    return DB_PATH


def _table_exists(con: duckdb.DuckDBPyConnection, name: str) -> bool:
    r = con.sql(
        "SELECT count(*) FROM information_schema.tables WHERE table_name = ?",
        params=[name],
    ).fetchone()
    return bool(r and r[0])


def _write_schema_sql(con: duckdb.DuckDBPyConnection) -> None:
    """Export table/view list for documentation."""
    rows = con.sql(
        """
        SELECT table_type, table_name
        FROM information_schema.tables
        WHERE table_schema = 'main'
        ORDER BY table_type, table_name
        """
    ).fetchall()
    lines = ["-- USGS NPWGD v3 DuckDB schema", ""]
    for ttype, tname in rows:
        lines.append(f"-- {ttype}: {tname}")
    (OUT / "duckdb_schema.sql").write_text("\n".join(lines) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--full",
        action="store_true",
        help="Also load full 209-column Excel table as ``samples``",
    )
    args = parser.parse_args()
    build_duckdb(include_full=args.full)


if __name__ == "__main__":
    main()

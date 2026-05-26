"""DuckDB connection and query helpers."""

from __future__ import annotations

import logging
from typing import Any

import duckdb
import pandas as pd

from usgs_npwgd.config import DB_PATH

logger = logging.getLogger(__name__)


def require_db() -> None:
    """Ensure the NPWGD DuckDB file exists.

    Raises:
        FileNotFoundError: If the database has not been built.
    """
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"{DB_PATH} not found. Run: cd usgs-npwgd && uv run python scripts/format_npwgd.py"
        )


def connect(*, read_only: bool = True) -> duckdb.DuckDBPyConnection:
    """Open a DuckDB connection to the NPWGD database.

    Args:
        read_only: Open read-only when True.

    Returns:
        Active DuckDB connection.
    """
    require_db()
    return duckdb.connect(str(DB_PATH), read_only=read_only)


def fetch(sql: str, params: list[Any] | None = None) -> pd.DataFrame:
    """Execute SQL and return results as a DataFrame.

    Args:
        sql: SQL query string.
        params: Optional positional parameters for the query.

    Returns:
        Query result table.
    """
    con = connect(read_only=True)
    try:
        if params:
            return con.execute(sql, params).df()
        return con.sql(sql).df()
    finally:
        con.close()

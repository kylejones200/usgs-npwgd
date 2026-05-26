"""Config-driven helpers for tutorial execution."""

from __future__ import annotations

import pandas as pd

from usgs_npwgd.duckdb_io import fetch
from usgs_npwgd.query_registry import sql_for
from usgs_npwgd.project_config import ProjectConfig


def npwgd_fetch(cfg: ProjectConfig) -> pd.DataFrame:
    """Run the NPWGD SQL query named in ``config.npwgd.query``.

    Args:
        cfg: Loaded tutorial configuration.

    Returns:
        Query result as a DataFrame.
    """
    name = cfg.npwgd["query"]
    return fetch(sql_for(name))


def npwgd_table(cfg: ProjectConfig, key: str = "water_chemistry_table") -> pd.DataFrame:
    """Load a DuckDB table named in ``config.npwgd``.

    Args:
        cfg: Loaded tutorial configuration.
        key: Key under ``npwgd`` holding the table name.

    Returns:
        Full table as a DataFrame.
    """
    table = cfg.npwgd[key]
    return fetch(f"SELECT * FROM {table}")

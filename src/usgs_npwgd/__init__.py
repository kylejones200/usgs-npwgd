"""USGS NPWGD v3 — DuckDB access and vectorized geochemistry helpers."""

from usgs_npwgd.config import DB_PATH, WORKSPACE_ROOT
from usgs_npwgd.duckdb_io import connect, fetch, require_db
from usgs_npwgd.geochem_calc import enrich_water_chemistry
from usgs_npwgd.project_config import ProjectConfig, load_config

__all__ = [
    "DB_PATH",
    "WORKSPACE_ROOT",
    "ProjectConfig",
    "connect",
    "enrich_water_chemistry",
    "fetch",
    "load_config",
    "require_db",
]

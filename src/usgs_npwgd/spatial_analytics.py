"""Spatial analytics workflows (variogram + exports)."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from usgs_npwgd.analytics import empirical_variogram, variogram_model_summary
from usgs_npwgd.plotting import plot_variogram
from usgs_npwgd.reporting import export_table, log_dataframe
from usgs_npwgd.project_config import ProjectConfig

logger = logging.getLogger(__name__)


def run_variogram_exports(
    pts: pd.DataFrame,
    cfg: ProjectConfig,
    *,
    value_col: str = "TDS",
    lon_col: str = "LONGITUDE",
    lat_col: str = "LATITUDE",
    label: str = "TDS",
) -> pd.DataFrame:
    """Compute empirical variogram, export CSVs, and plot.

    Args:
        pts: Sample locations with coordinates and values.
        cfg: Tutorial config (``outputs`` keys optional).
        value_col: Column to analyze.
        lon_col: Longitude column name.
        lat_col: Latitude column name.
        label: Title label for logs and plot.

    Returns:
        Empirical variogram table (may be empty).
    """
    if value_col not in pts.columns:
        return pd.DataFrame()

    def _path(key: str, default: str) -> Path:
        return cfg.output_path(key) if key in cfg.outputs else cfg.data_dir / default

    n_lags = int(cfg.param("variogram_n_lags", 12))
    vg = empirical_variogram(
        pts[lon_col].to_numpy(),
        pts[lat_col].to_numpy(),
        pts[value_col].to_numpy(),
        n_lags=n_lags,
    )
    if vg.empty:
        logger.info("Variogram skipped (%s): insufficient pairs", label)
        return vg

    export_table(vg, _path("variogram_empirical", "variogram_empirical.csv"), label=f"{label} variogram")
    params = variogram_model_summary(vg)
    export_table(params, _path("variogram_model", "variogram_model.csv"), label=f"{label} variogram model")
    log_dataframe(f"Empirical variogram ({label})", vg)
    row = params.iloc[0]
    logger.info(
        "%s variogram: nugget=%.0f sill=%.0f range≈%.1f km",
        label,
        row["nugget"],
        row["sill"],
        row["range_km"],
    )
    if "variogram_plot" in cfg.outputs or (cfg.data_dir / "variogram.png").parent.exists():
        plot_variogram(vg, _path("variogram_plot", "variogram.png"), title=f"{label} semivariogram")
        logger.info("Variogram plot saved to %s", _path("variogram_plot", "variogram.png"))
    return vg

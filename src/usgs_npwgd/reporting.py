"""Logging helpers for tutorial output."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


def log_dataframe(label: str, df: pd.DataFrame, *, max_rows: int = 12) -> None:
    """Log a DataFrame preview at INFO level.

    Args:
        label: Section title for the log.
        df: Table to preview.
        max_rows: Maximum rows to include.
    """
    preview = df.head(max_rows)
    logger.info("%s\n%s", label, preview.to_string(index=False))


def log_exceedance_counts(samples: pd.DataFrame) -> None:
    """Log acid and lead exceedance counts from flag columns.

    Args:
        samples: DataFrame with ``acid_risk`` and optional ``pb_exceedance``.
    """
    acid_n = int(samples["acid_risk"].sum())
    if acid_n:
        states = samples.loc[samples["acid_risk"], "state"].dropna().unique()
        logger.info(
            "Low pH (< 5.5): %d samples in %s",
            acid_n,
            ", ".join(sorted(states)),
        )
    if "pb_exceedance" in samples.columns:
        pb_n = int(samples["pb_exceedance"].fillna(False).sum())
        if pb_n:
            logger.info("Elevated Pb (> 10 µg/L): %d samples", pb_n)


def export_table(df: pd.DataFrame, path: Path, *, label: str | None = None) -> Path:
    """Write an analytics table to CSV and log the path.

    Args:
        df: Table to export.
        path: Destination ``.csv`` path.
        label: Optional description for the log line.

    Returns:
        Resolved output path.
    """
    path = path.resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    logger.info("Exported %s → %s (%d rows)", label or path.name, path, len(df))
    return path


def export_metrics(metrics: dict[str, float | int | str], path: Path, *, label: str | None = None) -> Path:
    """Export a one-row analytics summary dictionary."""
    return export_table(pd.DataFrame([metrics]), path, label=label)

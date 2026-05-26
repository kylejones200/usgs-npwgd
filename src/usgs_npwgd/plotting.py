"""Matplotlib helpers for geochemistry tutorials."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def _minimal_axes(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def plot_geochemistry_scatter(
    samples: pd.DataFrame,
    out_path: Path,
) -> Path:
    """Scatter pH vs ionic strength colored by calcite SI.

    Args:
        samples: DataFrame with ``ionic_strength``, ``pH``, ``SI_calcite``.
        out_path: Output PNG path.

    Returns:
        Path where the figure was saved.
    """
    fig, ax = plt.subplots(figsize=(8, 4))
    sc = ax.scatter(
        samples["ionic_strength"],
        samples["pH"],
        c=samples["SI_calcite"],
        s=30,
        cmap="coolwarm",
    )
    ax.set_xlabel("Ionic strength (molal)")
    ax.set_ylabel("pH")
    ax.set_title("USGS produced waters — pH vs ionic strength (calcite SI)")
    _minimal_axes(ax)
    plt.colorbar(sc, ax=ax, label="SI calcite")
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)
    return out_path


def plot_variogram(variogram: pd.DataFrame, out_path: Path, *, title: str = "Empirical variogram") -> Path:
    """Plot semivariance vs lag distance.

    Args:
        variogram: Columns ``lag_km``, ``semivariance``.
        out_path: Output PNG path.
        title: Chart title.

    Returns:
        Path where the figure was saved.
    """
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(variogram["lag_km"], variogram["semivariance"], "o-", markersize=5)
    ax.set_xlabel("Lag distance (km)")
    ax.set_ylabel("Semivariance γ(h)")
    ax.set_title(title)
    _minimal_axes(ax)
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)
    return out_path

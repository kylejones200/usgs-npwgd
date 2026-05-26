"""Vectorized aqueous geochemistry calculations."""

from __future__ import annotations

import numpy as np
import pandas as pd

from usgs_npwgd.config import (
    ACID_PH_THRESHOLD,
    LOG_KSP_CALCITE,
    MW_CALCIUM,
    MW_HCO3,
    PB_UG_L_THRESHOLD,
)

ION_PAIRS: tuple[tuple[str, int, float], ...] = (
    ("Ca_mg_L", 2, MW_CALCIUM),
    ("Mg_mg_L", 2, 24.31),
    ("Na_mg_L", 1, 22.99),
    ("K_mg_L", 1, 39.10),
    ("Cl_mg_L", -1, 35.45),
    ("SO4_mg_L", -2, 96.06),
    ("HCO3_mg_L", -1, MW_HCO3),
)


def ionic_strength_molal(df: pd.DataFrame) -> pd.Series:
    """Compute ionic strength (molal) from major ions.

    Args:
        df: Water chemistry with ``*_mg_L`` columns.

    Returns:
        Ionic strength per row (molal).
    """
    total = pd.Series(0.0, index=df.index)
    for col, charge, mw in ION_PAIRS:
        if col not in df.columns:
            continue
        m = df[col].fillna(0) / 1000.0 / mw
        total = total + m * (charge**2)
    return 0.5 * total


def activity_coefficient_davies(ionic_strength: pd.Series) -> pd.Series:
    """Davies activity coefficient for monovalent-dominated dilute waters.

    Args:
        ionic_strength: Ionic strength in molal.

    Returns:
        Activity coefficient values.
    """
    i = ionic_strength
    sqrt_i = np.sqrt(i)
    log_gamma = -0.5 * (sqrt_i / (1 + sqrt_i) - 0.3 * i)
    return 10 ** log_gamma


def enrich_water_chemistry(
    df: pd.DataFrame,
    *,
    acid_ph_threshold: float = ACID_PH_THRESHOLD,
    pb_ug_l_threshold: float = PB_UG_L_THRESHOLD,
) -> pd.DataFrame:
    """Add ionic strength, alkalinity, and calcite saturation index columns.

    Args:
        df: Tutorial-schema water chemistry DataFrame.
        acid_ph_threshold: pH below which ``acid_risk`` is flagged.
        pb_ug_l_threshold: Pb (µg/L) above which ``pb_exceedance`` is flagged.

    Returns:
        Copy of ``df`` with geochemistry metric columns appended.
    """
    ionic = ionic_strength_molal(df)
    gamma = activity_coefficient_davies(ionic)
    ca_m = (df["Ca_mg_L"] / 1000 / MW_CALCIUM) * gamma
    hco3_m = df["HCO3_mg_L"] / 1000 / MW_HCO3
    iap = ca_m * hco3_m
    si = np.log10(np.maximum(iap, 1e-20)) - LOG_KSP_CALCITE
    return df.assign(
        ionic_strength=ionic,
        alkalinity_meq_L=df["HCO3_mg_L"] / MW_HCO3,
        gamma_ca=gamma,
        SI_calcite=si,
        acid_risk=df["pH"].lt(acid_ph_threshold),
        pb_exceedance=df["Pb_ug_L"].gt(pb_ug_l_threshold)
        if "Pb_ug_L" in df.columns
        else False,
    )

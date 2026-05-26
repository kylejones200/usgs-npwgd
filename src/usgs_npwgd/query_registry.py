"""Map config query names to SQL strings."""

from __future__ import annotations

from usgs_npwgd import queries

REGISTRY: dict[str, str] = {
    "WATER_CHEMISTRY_MID_ATLANTIC": queries.WATER_CHEMISTRY_MID_ATLANTIC,
    "WATER_CHEMISTRY_TUTORIAL": queries.WATER_CHEMISTRY_TUTORIAL,
    "STATE_SUMMARY_MID_ATLANTIC": queries.STATE_SUMMARY_MID_ATLANTIC,
    "TDS_BY_STATE": queries.TDS_BY_STATE,
    "TDS_BY_BASIN": queries.TDS_BY_BASIN,
    "PLAYTYPE_SCREENING": queries.PLAYTYPE_SCREENING,
    "METALS_EXCEEDANCES": queries.METALS_EXCEEDANCES,
    "MEDIAN_CHLORIDE": queries.MEDIAN_CHLORIDE,
    "PA_LOCATIONS_TDS": queries.PA_LOCATIONS_TDS,
    "MID_ATLANTIC_LOCATIONS": queries.MID_ATLANTIC_LOCATIONS,
    "SAMPLE_COUNTS_BY_STATE": queries.SAMPLE_COUNTS_BY_STATE,
    "SHALE_TDS_STATS": queries.SHALE_TDS_STATS,
    "CONDUCTIVITY_PROXY": queries.CONDUCTIVITY_PROXY,
    "STATE_TDS_PH_CORR": queries.STATE_TDS_PH_CORR,
    "PLAYTYPE_HIGH_TDS_RATE": queries.PLAYTYPE_HIGH_TDS_RATE,
    "METALS_BASELINE_RATES": queries.METALS_BASELINE_RATES,
    "PH_UNIVARIATE_REGRESSION_MID_ATLANTIC": queries.PH_UNIVARIATE_REGRESSION_MID_ATLANTIC,
    "PH_UNIVARIATE_REGRESSION_NATIONAL": queries.PH_UNIVARIATE_REGRESSION_NATIONAL,
}


def sql_for(name: str) -> str:
    """Return SQL for a registered query name.

    Args:
        name: Key from ``config.yaml`` ``npwgd.query``.

    Returns:
        SQL string.

    Raises:
        KeyError: If the query name is unknown.
    """
    return REGISTRY[name]

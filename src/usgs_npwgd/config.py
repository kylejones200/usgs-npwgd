"""Paths and constants for USGS NPWGD data."""

from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parents[3]
NPWGD_DIR = WORKSPACE_ROOT / "usgs-npwgd"
FORMATTED_DIR = NPWGD_DIR / "formatted"
DB_PATH = FORMATTED_DIR / "npwgd.duckdb"

MID_ATLANTIC_STATES = (
    "Pennsylvania",
    "New York",
    "New Jersey",
    "Delaware",
    "Maryland",
)

LOG_KSP_CALCITE = -8.48
MW_CALCIUM = 40.08
MW_HCO3 = 61.02
ACID_PH_THRESHOLD = 5.5
PB_UG_L_THRESHOLD = 10.0

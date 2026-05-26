"""Named SQL queries for course tutorials (DuckDB-first)."""

from __future__ import annotations

WATER_CHEMISTRY_MID_ATLANTIC = """
SELECT * FROM water_chemistry_mid_atlantic
"""

WATER_CHEMISTRY_TUTORIAL = """
SELECT * FROM water_chemistry_tutorial
"""

STATE_SUMMARY_MID_ATLANTIC = """
SELECT
    state,
    count(*) AS n,
    round(avg(pH), 2) AS mean_pH,
    round(avg(TDS_mg_L), 0) AS mean_TDS
FROM water_chemistry_mid_atlantic
GROUP BY state
ORDER BY n DESC
"""

TDS_BY_STATE = """
SELECT
    STATE AS state,
    count(*) AS n,
    round(avg(TDS), 0) AS mean_TDS,
    round(avg(PH), 2) AS mean_pH
FROM samples_chemistry
WHERE TDS IS NOT NULL
GROUP BY STATE
ORDER BY n DESC
LIMIT 15
"""

TDS_BY_BASIN = """
SELECT
    BASIN AS basin,
    count(*) AS n,
    round(avg(TDS), 0) AS mean_TDS
FROM samples_chemistry
WHERE BASIN IS NOT NULL AND TDS IS NOT NULL
GROUP BY BASIN
ORDER BY n DESC
LIMIT 10
"""

PLAYTYPE_SCREENING = """
SELECT
    PLAYTYPE AS play_type,
    count(*) AS n,
    sum(CASE WHEN TDS > 100000 THEN 1 ELSE 0 END) AS high_tds_count,
    sum(CASE WHEN PH < 5.5 THEN 1 ELSE 0 END) AS low_ph_count
FROM samples_chemistry
WHERE PLAYTYPE IS NOT NULL
GROUP BY PLAYTYPE
ORDER BY high_tds_count DESC
"""

METALS_EXCEEDANCES = """
SELECT
    site_id,
    state,
    county,
    Pb_ug_L,
    As_ug_L
FROM water_chemistry_tutorial
WHERE Pb_ug_L > 10 OR As_ug_L > 50
ORDER BY Pb_ug_L DESC NULLS LAST
"""

MEDIAN_CHLORIDE = """
SELECT median(Cl_mg_L) AS median_Cl
FROM water_chemistry_tutorial
WHERE Cl_mg_L IS NOT NULL
"""

PA_LOCATIONS_TDS = """
SELECT
    LONGITUDE,
    LATITUDE,
    TDS
FROM locations_pennsylvania
WHERE TDS IS NOT NULL
"""

MID_ATLANTIC_LOCATIONS = """
SELECT
    IDUSGS,
    LONGITUDE,
    LATITUDE,
    STATE,
    COUNTY,
    TDS,
    PH
FROM mid_atlantic
WHERE LONGITUDE IS NOT NULL
"""

SAMPLE_COUNTS_BY_STATE = """
SELECT STATE AS state, count(*) AS n
FROM samples_chemistry
WHERE STATE IS NOT NULL
GROUP BY STATE
ORDER BY n DESC
LIMIT 20
"""

SHALE_TDS_STATS = """
SELECT
    round(avg(TDS), 0) AS mean_TDS,
    round(avg(PH), 2) AS mean_pH,
    count(*) AS n
FROM samples_chemistry
WHERE PLAYTYPE = 'Shale' AND TDS IS NOT NULL
"""

CONDUCTIVITY_PROXY = """
SELECT
    round(avg(TDS), 0) AS mean_TDS,
    round(avg(100000.0 / NULLIF(TDS, 0)), 2) AS resistivity_proxy_ohm_m
FROM samples_chemistry
WHERE TDS > 0
LIMIT 1
"""

STATE_TDS_PH_CORR = """
SELECT
    corr(TDS, PH) AS corr_tds_ph,
    corr(Ca, Cl) AS corr_ca_cl,
    count(*) AS n
FROM samples_chemistry
WHERE TDS IS NOT NULL AND PH IS NOT NULL AND PH BETWEEN 0 AND 14
"""

PLAYTYPE_HIGH_TDS_RATE = """
SELECT
    PLAYTYPE,
    count(*) AS n,
    avg(CASE WHEN TDS > 100000 THEN 1.0 ELSE 0.0 END) AS high_tds_rate,
    avg(CASE WHEN PH < 5.5 THEN 1.0 ELSE 0.0 END) AS low_ph_rate
FROM samples_chemistry
WHERE PLAYTYPE IS NOT NULL
GROUP BY PLAYTYPE
HAVING count(*) >= 100
ORDER BY high_tds_rate DESC
"""

METALS_BASELINE_RATES = """
SELECT
    avg(CASE WHEN Pb_ug_L > 10 THEN 1.0 ELSE 0.0 END) AS pb_exceed_rate,
    avg(CASE WHEN As_ug_L > 50 THEN 1.0 ELSE 0.0 END) AS as_exceed_rate,
    count(*) AS n
FROM water_chemistry_tutorial
WHERE Pb_ug_L IS NOT NULL OR As_ug_L IS NOT NULL
"""

PH_UNIVARIATE_REGRESSION_MID_ATLANTIC = """
SELECT
    'Ca_mg_L' AS predictor,
    regr_slope(pH, Ca_mg_L) AS slope,
    regr_intercept(pH, Ca_mg_L) AS intercept,
    regr_r2(pH, Ca_mg_L) AS r2,
    regr_count(pH, Ca_mg_L) AS n
FROM water_chemistry_mid_atlantic
WHERE pH BETWEEN 0 AND 14 AND Ca_mg_L IS NOT NULL
UNION ALL
SELECT
    'Cl_mg_L',
    regr_slope(pH, Cl_mg_L),
    regr_intercept(pH, Cl_mg_L),
    regr_r2(pH, Cl_mg_L),
    regr_count(pH, Cl_mg_L)
FROM water_chemistry_mid_atlantic
WHERE pH BETWEEN 0 AND 14 AND Cl_mg_L IS NOT NULL
UNION ALL
SELECT
    'TDS_mg_L',
    regr_slope(pH, TDS_mg_L),
    regr_intercept(pH, TDS_mg_L),
    regr_r2(pH, TDS_mg_L),
    regr_count(pH, TDS_mg_L)
FROM water_chemistry_mid_atlantic
WHERE pH BETWEEN 0 AND 14 AND TDS_mg_L IS NOT NULL
UNION ALL
SELECT
    'HCO3_mg_L',
    regr_slope(pH, HCO3_mg_L),
    regr_intercept(pH, HCO3_mg_L),
    regr_r2(pH, HCO3_mg_L),
    regr_count(pH, HCO3_mg_L)
FROM water_chemistry_mid_atlantic
WHERE pH BETWEEN 0 AND 14 AND HCO3_mg_L IS NOT NULL
ORDER BY predictor
"""

PH_UNIVARIATE_REGRESSION_NATIONAL = """
SELECT
    'Ca' AS predictor,
    regr_slope(PH, Ca) AS slope,
    regr_intercept(PH, Ca) AS intercept,
    regr_r2(PH, Ca) AS r2,
    regr_count(PH, Ca) AS n
FROM samples_chemistry
WHERE PH BETWEEN 0 AND 14 AND Ca IS NOT NULL
UNION ALL
SELECT
    'Cl',
    regr_slope(PH, Cl),
    regr_intercept(PH, Cl),
    regr_r2(PH, Cl),
    regr_count(PH, Cl)
FROM samples_chemistry
WHERE PH BETWEEN 0 AND 14 AND Cl IS NOT NULL
UNION ALL
SELECT
    'TDS',
    regr_slope(PH, TDS),
    regr_intercept(PH, TDS),
    regr_r2(PH, TDS),
    regr_count(PH, TDS)
FROM samples_chemistry
WHERE PH BETWEEN 0 AND 14 AND TDS IS NOT NULL
ORDER BY predictor
"""

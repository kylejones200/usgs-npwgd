"""Reusable analytics helpers (vectorized / scipy, not summary tables only)."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats


def correlation_matrix(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Pearson correlation matrix for numeric columns.

    Args:
        df: Input data.
        columns: Column names to include.

    Returns:
        Symmetric correlation matrix.
    """
    numeric = df[columns].apply(pd.to_numeric, errors="coerce")
    return numeric.corr(method="pearson")


def ols_fit(y: pd.Series, x: pd.Series) -> dict[str, float]:
    """Simple linear regression y ~ x.

    Args:
        y: Response variable.
        x: Predictor variable.

    Returns:
        Dictionary with slope, intercept, r2, p_value, n.
    """
    mask = y.notna() & x.notna()
    yv = y[mask].to_numpy(dtype=float)
    xv = x[mask].to_numpy(dtype=float)
    if len(yv) < 3:
        return {"slope": np.nan, "intercept": np.nan, "r2": np.nan, "p_value": np.nan, "n": float(len(yv))}
    slope, intercept, r, p_value, _ = stats.linregress(xv, yv)
    return {
        "slope": float(slope),
        "intercept": float(intercept),
        "r2": float(r**2),
        "p_value": float(p_value),
        "n": float(len(yv)),
    }


def rmse(observed: np.ndarray, predicted: np.ndarray) -> float:
    """Root mean square error."""
    diff = observed - predicted
    return float(np.sqrt(np.mean(diff**2)))


def mae(observed: np.ndarray, predicted: np.ndarray) -> float:
    """Mean absolute error."""
    return float(np.mean(np.abs(observed - predicted)))


def gutenberg_richter_b(magnitudes: np.ndarray) -> dict[str, float]:
    """Estimate b-value from log10(magnitude) vs event order (exploratory).

    Args:
        magnitudes: Event magnitudes (positive).

    Returns:
        Slope (b-related), intercept, r2 of log-linear fit.
    """
    m = np.sort(magnitudes[magnitudes > 0])[::-1]
    if len(m) < 3:
        return {"b_slope": np.nan, "intercept": np.nan, "r2": np.nan}
    log_m = np.log10(m)
    ranks = np.arange(1, len(m) + 1, dtype=float)
    log_r = np.log10(ranks)
    slope, intercept, r, _, _ = stats.linregress(log_r, log_m)
    return {"b_slope": float(slope), "intercept": float(intercept), "r2": float(r**2)}


def idw_leave_one_out_rmse(
    coords: np.ndarray,
    values: np.ndarray,
    power: float = 2.0,
) -> float:
    """Leave-one-out cross-validation RMSE for inverse-distance interpolation.

    Args:
        coords: Nx2 array (lon, lat).
        values: Sample values.
        power: IDW exponent.

    Returns:
        LOO-CV RMSE.
    """
    n = len(values)
    errors = np.zeros(n)
    for i in range(n):
        mask = np.arange(n) != i
        d = np.hypot(coords[mask, 0] - coords[i, 0], coords[mask, 1] - coords[i, 1])
        d = np.where(d == 0, 1e-6, d)
        w = 1 / d**power
        pred = float(np.sum(w * values[mask]) / np.sum(w))
        errors[i] = values[i] - pred
    return float(np.sqrt(np.mean(errors**2)))


def contingency_odds_ratio(table: pd.DataFrame) -> dict[str, float]:
    """Odds ratio for 2x2 table with columns [exposed, not_exposed] x [outcome, no_outcome].

    Args:
        table: DataFrame indexed by exposure, columns outcome counts.

    Returns:
        Odds ratio and chi-square p-value.
    """
    if table.shape != (2, 2):
        return {"odds_ratio": np.nan, "chi2_p": np.nan}
    a, b = table.iloc[0, 0], table.iloc[0, 1]
    c, d = table.iloc[1, 0], table.iloc[1, 1]
    or_val = (a * d) / max(b * c, 1e-9)
    chi2, p, _, _ = stats.chi2_contingency(table.to_numpy())
    return {"odds_ratio": float(or_val), "chi2_p": float(p), "chi2_stat": float(chi2)}


def peclet_number(velocity: float, length: float, dispersion: float) -> float:
    """Peclet number Pe = vL/D."""
    return float(velocity * length / dispersion)


def breakthrough_distance(
    velocity: float,
    dispersion: float,
    time_days: float,
    fraction: float = 0.05,
) -> float:
    """Approximate distance where C/C0 = fraction (Gaussian tail scaling)."""
    # Characteristic length scale ~ sqrt(4 D t)
    scale = np.sqrt(4 * dispersion * time_days)
    # Advective displacement
    advect = velocity * time_days
    return float(advect + 2 * scale * np.sqrt(-np.log(fraction)))


def multivariate_ols(
    y: pd.Series,
    predictors: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Ordinary least squares with multiple predictors (vectorized lstsq).

    Args:
        y: Response variable.
        predictors: Predictor columns (aligned with ``y``).

    Returns:
        Coefficient table and summary metrics (r2, n, rmse).
    """
    mask = y.notna()
    for col in predictors.columns:
        mask &= predictors[col].notna()
    yv = y[mask].to_numpy(dtype=float)
    xdf = predictors[mask].astype(float)
    n, p = xdf.shape
    if n < p + 2:
        empty = pd.DataFrame(columns=["term", "coefficient"])
        return empty, {"r2": np.nan, "n": float(n), "rmse": np.nan}
    x = np.column_stack([np.ones(n), xdf.to_numpy()])
    coef, _, _, _ = np.linalg.lstsq(x, yv, rcond=None)
    pred = x @ coef
    resid = yv - pred
    ss_res = float(np.sum(resid**2))
    ss_tot = float(np.sum((yv - yv.mean()) ** 2))
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else np.nan
    terms = ["intercept", *list(predictors.columns)]
    table = pd.DataFrame({"term": terms, "coefficient": coef})
    summary = {"r2": float(r2), "n": float(n), "rmse": float(np.sqrt(ss_res / n))}
    return table, summary


def empirical_variogram(
    longitude: np.ndarray,
    latitude: np.ndarray,
    values: np.ndarray,
    *,
    n_lags: int = 12,
    max_pairs: int = 8000,
    seed: int = 42,
) -> pd.DataFrame:
    """Bin pairwise semivariance by distance (vectorized upper triangle).

    Args:
        longitude: Sample longitudes (degrees).
        latitude: Sample latitudes (degrees).
        values: Sample attribute (e.g. TDS).
        n_lags: Number of distance bins.
        max_pairs: Cap on pair count for large sets (random subsample).
        seed: RNG seed when subsampling sites.

    Returns:
        DataFrame with lag_km, semivariance, n_pairs.
    """
    lon = np.asarray(longitude, dtype=float)
    lat = np.asarray(latitude, dtype=float)
    z = np.asarray(values, dtype=float)
    valid = np.isfinite(lon) & np.isfinite(lat) & np.isfinite(z)
    lon, lat, z = lon[valid], lat[valid], z[valid]
    n = len(z)
    if n < 4:
        return pd.DataFrame(columns=["lag_km", "semivariance", "n_pairs"])

    if n > int(np.sqrt(2 * max_pairs)) + 2:
        rng = np.random.default_rng(seed)
        idx = rng.choice(n, size=min(n, int(np.sqrt(2 * max_pairs)) + 2), replace=False)
        lon, lat, z = lon[idx], lat[idx], z[idx]
        n = len(z)

    lat0 = np.radians(np.mean(lat))
    x_km = lon * 111.32 * np.cos(lat0)
    y_km = lat * 110.574
    i, j = np.triu_indices(n, k=1)
    h = np.hypot(x_km[i] - x_km[j], y_km[i] - y_km[j])
    gamma = 0.5 * (z[i] - z[j]) ** 2
    h_max = float(np.percentile(h, 95))
    if h_max <= 0:
        return pd.DataFrame(columns=["lag_km", "semivariance", "n_pairs"])
    bins = np.linspace(0, h_max, n_lags + 1)
    lag_idx = np.digitize(h, bins) - 1
    rows = []
    for k in range(n_lags):
        in_bin = lag_idx == k
        if not in_bin.any():
            continue
        rows.append(
            {
                "lag_km": float(0.5 * (bins[k] + bins[k + 1])),
                "semivariance": float(gamma[in_bin].mean()),
                "n_pairs": int(in_bin.sum()),
            }
        )
    return pd.DataFrame(rows)


def variogram_model_summary(variogram: pd.DataFrame) -> pd.DataFrame:
    """Estimate nugget, sill, and practical range from an empirical variogram.

    Args:
        variogram: Output of :func:`empirical_variogram`.

    Returns:
        Single-row parameter summary.
    """
    if variogram.empty:
        return pd.DataFrame(
            [{"model": "empirical", "nugget": np.nan, "sill": np.nan, "range_km": np.nan}]
        )
    sill = float(variogram["semivariance"].max())
    nugget = float(variogram["semivariance"].iloc[0])
    threshold = nugget + 0.95 * max(sill - nugget, 0)
    reached = variogram.loc[variogram["semivariance"] >= threshold]
    range_km = float(reached["lag_km"].iloc[0]) if len(reached) else float(variogram["lag_km"].max())
    return pd.DataFrame(
        [{"model": "empirical", "nugget": nugget, "sill": sill, "range_km": range_km}]
    )

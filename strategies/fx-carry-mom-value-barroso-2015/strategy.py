"""Optimal currency portfolios: carry, momentum and value reversal combined.

Paper: Barroso, P. and Santa-Clara, P. (2015), "Beyond the Carry Trade: Optimal
Currency Portfolios", Journal of Financial and Quantitative Analysis 50(5),
1037-1056. doi:10.1017/s0022109015000460

Rules (meta.json "rules"):
1. Universe: six currency pairs, each an ETF matched with a Yahoo spot rate:
   FXE with EURUSD=X, FXB with GBPUSD=X, FXA with AUDUSD=X, FXY with JPY=X,
   FXF with CHF=X, FXC with CAD=X. Define the spot value S_i as US dollars per
   unit of foreign currency. Use the quote as-is for EURUSD=X, GBPUSD=X and
   AUDUSD=X, and S_i = 1 / quote for JPY=X, CHF=X and CAD=X. The six spot
   tickers always get weight 0.
2. Rebalance on the last NYSE session of each month (t). Use the daily adjusted
   closes up to and including t. Treat non-positive or missing spot quotes as
   missing and forward-fill them for at most 5 sessions.
3. Momentum: MOM_i = ETF_i close at t divided by ETF_i close 63 sessions
   earlier, minus 1.
4. Carry proxy: for every session s, G_i(s) = ln(ETF_i close at s) - ln(S_i at s).
   CARRY_i = mean of G_i over the 21 sessions t-20..t minus mean of G_i over
   the 21 sessions t-272..t-252.
5. Value reversal: REV_i = -(ln S_i(t) - ln S_i(t-630)).
6. A currency is eligible only if all three signals can be computed (at least
   631 sessions of history with valid ETF and spot values at every point used).
   If fewer than 4 currencies are eligible, hold all cash.
7. For each signal separately, standardize across the eligible currencies:
   z = (x - mean) / std (population, ddof=0). If the std is zero, set that
   signal's z-scores to 0.
8. Composite score: C_i = (z_CARRY_i + z_MOM_i + z_REV_i) / 3.
9. Target weight of each eligible ETF: w_i = C_i / sum_j |C_j|. Gross exposure
   is 100% of NAV and net dollar exposure is zero. Ineligible currencies and all
   spot tickers get weight 0. If sum_j |C_j| is 0, hold all cash.
10. The NAV is the collateral for the long-short book and earns the T-bill rate
    as cash. Hold the weights until the next month-end rebalance.

Implementation notes
* The last row of ``prices`` is t (position -1). Momentum uses positions -1 and
  -64; the recent carry window is positions -21..-1, the old one -273..-253;
  reversal uses positions -1 and -631. lookback = 700 covers the 631 rows needed.
* Only spot quotes are forward-filled (limit 5, within the window passed in),
  as rule 2 says. ETF closes are not filled: a missing, non-finite or
  non-positive ETF close at any point used makes that currency ineligible.
  The spot fill happens before the 1/quote inversion (equivalent either way).
* "Standard deviation is zero" is read literally (std <= 0, or not finite).
* The engine's forced first decision is not a month-end; the latest row is
  used as t there as well.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# (ETF, Yahoo spot ticker, True if the quote is foreign units per USD and must be inverted)
PAIRS = (
    ("FXE", "EURUSD=X", False),
    ("FXY", "JPY=X", True),
    ("FXB", "GBPUSD=X", False),
    ("FXF", "CHF=X", True),
    ("FXA", "AUDUSD=X", False),
    ("FXC", "CAD=X", True),
)

MOM_LAG = 63
CARRY_WINDOW = 21
CARRY_LAG = 252
REV_LAG = 630
FFILL_LIMIT = 5
MIN_ELIGIBLE = 4
MIN_ROWS = REV_LAG + 1


def _valid(series: pd.Series) -> pd.Series:
    """Copy of the series with missing, non-finite and non-positive values as NaN."""
    s = series.astype(float)
    return s.where(np.isfinite(s) & (s > 0.0))


def _signals(etf: np.ndarray, spot: np.ndarray) -> tuple[float, float, float] | None:
    """(MOM, CARRY, REV) for one currency, or None if any point used is invalid."""
    log_etf = np.log(etf)
    log_spot = np.log(spot)
    g = log_etf - log_spot
    recent = g[-CARRY_WINDOW:]
    old = g[-(CARRY_LAG + CARRY_WINDOW):-CARRY_LAG]
    points = np.array([etf[-1], etf[-1 - MOM_LAG], spot[-1], spot[-1 - REV_LAG]])
    if not (np.isfinite(points).all() and np.isfinite(recent).all() and np.isfinite(old).all()):
        return None
    mom = etf[-1] / etf[-1 - MOM_LAG] - 1.0
    carry = recent.mean() - old.mean()
    rev = -(log_spot[-1] - log_spot[-1 - REV_LAG])
    return float(mom), float(carry), float(rev)


def _zscore(x: np.ndarray) -> np.ndarray:
    sd = float(np.std(x))
    if not math.isfinite(sd) or sd <= 0.0:
        return np.zeros_like(x)
    return (x - x.mean()) / sd


class Strategy(BaseStrategy):
    universe = [
        "FXE", "FXY", "FXB", "FXF", "FXA", "FXC",
        "EURUSD=X", "JPY=X", "GBPUSD=X", "CHF=X", "AUDUSD=X", "CAD=X",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < MIN_ROWS:
            return out

        names: list[str] = []
        rows: list[tuple[float, float, float]] = []
        for etf, quote, invert in PAIRS:
            e = _valid(prices[etf]).to_numpy()
            q = _valid(prices[quote]).ffill(limit=FFILL_LIMIT).to_numpy()
            s = 1.0 / q if invert else q
            sig = _signals(e, s)
            if sig is not None:
                names.append(etf)
                rows.append(sig)

        if len(names) < MIN_ELIGIBLE:
            return out

        x = np.array(rows, dtype=float)
        z = np.column_stack([_zscore(x[:, k]) for k in range(x.shape[1])])
        composite = z.mean(axis=1)
        gross = float(np.abs(composite).sum())
        if not math.isfinite(gross) or gross <= 0.0:
            return out

        for name, c in zip(names, composite):
            out[name] = float(c / gross)
        return out

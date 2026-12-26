"""Equities hedged with a VaR-calibrated long VIX futures sleeve.

Paper: Briere, M., Burgues, A. and Signori, O. (2010), "Volatility Exposure for
Strategic Asset Allocation", The Journal of Portfolio Management 36(3).
doi:10.3905/jpm.2010.36.3.105

Rules (meta.json "rules"):
1. Rebalance at the last session of each month, using daily adjusted closes of
   SPY and VIXY up to and including that day.
2. For each of the two ETFs, compute rolling 21-session simple returns (close
   today divided by close 21 sessions earlier, minus 1), one for every session,
   keeping the most recent 672 of them (overlapping). Use only dates on which
   both ETFs have a price. If fewer than 252 such returns exist, hold nothing.
3. For each return series compute the mean m, the standard deviation s (dividing
   by n), the skewness S (third central moment over s cubed) and the excess
   kurtosis K (fourth central moment over s to the fourth, minus 3).
4. With z = -2.3263 (the 1% normal quantile), compute the Cornish-Fisher quantile
   w = z + (z^2 - 1)*S/6 + (z^3 - 3z)*K/24 - (2z^3 - 5z)*S^2/36. The 99% monthly
   modified Value-at-Risk is VaR = -(m + w*s).
5. The expansion breaks down for very skewed series. So if w is greater than -1,
   or VaR is not positive, replace that ETF's VaR with the historical one: minus
   the 1st percentile (linear interpolation) of the same return series.
6. Leverage L = VaR of SPY divided by VaR of VIXY, capped at 1. If either VaR is
   still not positive, set L = 0.
7. Target weights: SPY 63%, VIXY +37% times L. The rest of the capital stays in
   cash, which earns nothing.

Implementation notes
* "Dates on which both ETFs have a price": rows with a missing price are dropped
  first, and the 21-session returns are computed on the remaining rows.
* lookback = 693 rows, which gives at most 672 returns of 21 sessions.
* A series with zero standard deviation has no skewness or kurtosis, so it uses
  the historical VaR.
* The engine's one forced initial decision is not a month-end; the same
  calculation is applied to the data available on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_SESSIONS = 21
MAX_RETURNS = 672
MIN_RETURNS = 252
Z = -2.3263
MAX_PLAUSIBLE_QUANTILE = -1.0
MAX_LEVERAGE = 1.0
EQUITY_WEIGHT = 0.63
VOL_WEIGHT = 0.37


def historical_var(returns: np.ndarray) -> float:
    """Minus the 1st percentile of the returns (linear interpolation)."""
    return float(-np.percentile(returns, 1))


def modified_var(returns: np.ndarray) -> float:
    """99% Cornish-Fisher VaR, with the historical VaR as the fallback."""
    m = float(returns.mean())
    s = float(returns.std(ddof=0))
    if s <= 0.0:
        return historical_var(returns)
    deviations = returns - m
    skew = float((deviations ** 3).mean()) / s ** 3
    kurt = float((deviations ** 4).mean()) / s ** 4 - 3.0
    w = (
        Z
        + (Z ** 2 - 1.0) * skew / 6.0
        + (Z ** 3 - 3.0 * Z) * kurt / 24.0
        - (2.0 * Z ** 3 - 5.0 * Z) * skew ** 2 / 36.0
    )
    var = -(m + w * s)
    if w > MAX_PLAUSIBLE_QUANTILE or var <= 0.0:
        return historical_var(returns)
    return var


class Strategy(BaseStrategy):
    universe = ["SPY", "VIXY"]
    rebalance = "M"
    lookback = MAX_RETURNS + RETURN_SESSIONS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        both = prices[["SPY", "VIXY"]].dropna()
        returns = (both / both.shift(RETURN_SESSIONS) - 1.0).dropna().iloc[-MAX_RETURNS:]
        if len(returns) < MIN_RETURNS:
            return {}

        var_spy = modified_var(returns["SPY"].to_numpy(dtype=float))
        var_vixy = modified_var(returns["VIXY"].to_numpy(dtype=float))
        if var_spy > 0.0 and var_vixy > 0.0:
            leverage = min(var_spy / var_vixy, MAX_LEVERAGE)
        else:
            leverage = 0.0

        return {"SPY": EQUITY_WEIGHT, "VIXY": float(VOL_WEIGHT * leverage)}

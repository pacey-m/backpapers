"""Harvesting the volatility risk premium at equity-like tail risk.

Paper: Brière, M., Burgues, A. and Signori, O. (2010), "Volatility Exposure for
Strategic Asset Allocation", The Journal of Portfolio Management 36(3).
doi:10.3905/jpm.2010.36.3.105

Rules (meta.json "rules"):
1. Rebalance on the last session of each month, using daily adjusted closes up
   to and including that date (all available history, at most about 700
   sessions). The position is always a short in VIXY; there is no timing signal.
2. Form overlapping 21-session simple returns, one ending on each session of the
   window, for two series: a long position in SPY, r = SPY(t)/SPY(t-21) - 1, and
   a short position in VIXY, r = -(VIXY(t)/VIXY(t-21) - 1). Use only dates on
   which both SPY and VIXY have prices, so both series cover the same period.
3. For each series compute the mean m, standard deviation s, skewness S and
   excess kurtosis K (plain sample moments). With z = -2.3263 (1% quantile of
   the normal distribution), compute the Cornish-Fisher quantile
   w = z + (z^2 - 1)*S/6 + (z^3 - 3z)*K/24 - (2z^3 - 5z)*S^2/36.
4. The 99% modified Value-at-Risk of each series is -(m + w*s). If this is
   smaller than the normal Value-at-Risk -(m + z*s), use the normal value
   instead.
5. Leverage L = modified VaR of SPY divided by modified VaR of the short VIXY
   series.
6. Set the VIXY weight to -L, limited to the range -0.5 to 0. SPY's weight is
   always 0. The rest of the capital is uninvested cash.
7. If fewer than 252 sessions of common history are available, or either VaR is
   not positive, hold no position.

Implementation notes
* Rows without both prices are dropped before the 21-row returns are taken.
* "252 sessions of common history" is read as 252 rows of joint prices.
* The moments are population moments (ddof=0): S = mean((r-m)^3)/s^3 and
  K = mean((r-m)^4)/s^4 - 3.
* A series with zero standard deviation has no defined VaR, so no position is
  held.
* lookback = 700 sessions.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZON = 21
MIN_SESSIONS = 252
Z = -2.3263
MAX_SHORT = 0.5


def _modified_var(returns: np.ndarray) -> float:
    """99% Cornish-Fisher VaR, floored at the normal VaR (NaN if undefined)."""
    m = float(returns.mean())
    dev = returns - m
    s = math.sqrt(float((dev ** 2).mean()))
    if not s > 0.0:
        return math.nan
    skew = float((dev ** 3).mean()) / s ** 3
    kurt = float((dev ** 4).mean()) / s ** 4 - 3.0
    w = (
        Z
        + (Z ** 2 - 1.0) * skew / 6.0
        + (Z ** 3 - 3.0 * Z) * kurt / 24.0
        - (2.0 * Z ** 3 - 5.0 * Z) * skew ** 2 / 36.0
    )
    modified = -(m + w * s)
    normal = -(m + Z * s)
    return max(modified, normal)


class Strategy(BaseStrategy):
    universe = ["VIXY", "SPY"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"VIXY": 0.0, "SPY": 0.0}

        joint = prices[["SPY", "VIXY"]].dropna()
        if len(joint) < MIN_SESSIONS:
            return flat

        returns = (joint / joint.shift(HORIZON) - 1.0).iloc[HORIZON:]
        spy_var = _modified_var(returns["SPY"].to_numpy(dtype=float))
        short_var = _modified_var(-returns["VIXY"].to_numpy(dtype=float))
        if not (spy_var > 0.0 and short_var > 0.0):
            return flat

        leverage = spy_var / short_var
        return {"VIXY": float(-min(leverage, MAX_SHORT)), "SPY": 0.0}

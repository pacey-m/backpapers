"""GSADF explosive-episode filter on Bitcoin and Ethereum.

Paper: Wang, Y. (2026), "Crypto Bubbles in a Maturing Market: Evidence from
Bitcoin and Ethereum", Advances in Economics Management and Political Sciences.
doi:10.54254/2754-1169/2026.ab40136
(The paper is a bubble-monitoring study; the trading rule below is our own.)

Rules (meta.json "rules"):
1. Universe: BTC-USD and ETH-USD, each with a 50% capital slice; a slice not
   invested stays in cash.
2. Decision at the last session of each week (crypto calendar, UTC days).
3. For each coin take the last 250 daily closes and use the log price series y.
4. Backward sup-ADF (BSADF) statistic: for each start index s in the 250-day
   window, stepping by 10 days, with the end fixed at the current day and a
   minimum window of 40 observations, run the ADF regression with a constant
   and 1 lagged difference: dy_t = a + b*y_{t-1} + c*dy_{t-1} + e. Compute the
   t-statistic of b. The BSADF statistic is the maximum of these t-statistics
   over all valid start points.
5. The signal is on if the BSADF statistic exceeds a fixed critical value of
   1.5, an approximation of the 99% critical value for this window size.
6. While the signal is on, hold the coin long at a 50% weight. When it is off,
   the weight is 0. No shorting and no leverage.
7. Expected to be out of each coin most of the time, likely well over a third
   of the time.

Implementation notes
* The window is the last 250 closes y[0..249] (index 249 = decision day).
  Start points are s = 0, 10, 20, ...; the sub-sample y[s..249] has 250 - s
  observations (log prices), and start points with fewer than 40 are skipped,
  so s runs from 0 to 210.
* Within a sub-sample of n log prices, the regression uses the n - 2 rows
  where both dy_t and dy_{t-1} exist. OLS via numpy least squares; the
  t-statistic of b is b / sqrt(s^2 * [(X'X)^-1]_bb) with s^2 = SSR / (N - 3).
  A start point whose regression is degenerate (non-finite or zero standard
  error) is skipped; if none is valid the signal is off.
* A coin with fewer than 250 valid (finite, positive) closes gets weight 0.
* On every weekly decision each coin is set to 0.5 when its signal is on and
  0 when off (simplest reading of "hold at a 50% weight"), so an "on" coin is
  rebalanced back to 50% each week. Total weight never exceeds 1.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250
STEP = 10
MIN_OBS = 40
CRITICAL_VALUE = 1.5
SLICE = 0.5


def _adf_tstat(y: np.ndarray) -> float:
    """t-statistic of b in dy_t = a + b*y_{t-1} + c*dy_{t-1} + e (NaN if degenerate)."""
    dy = np.diff(y)
    target = dy[1:]
    x = np.column_stack([np.ones(len(target)), y[1:-1], dy[:-1]])
    n_obs, k = x.shape
    if n_obs <= k:
        return float("nan")
    xtx = x.T @ x
    if not np.all(np.isfinite(xtx)) or np.linalg.matrix_rank(xtx) < k:
        return float("nan")
    beta, _, _, _ = np.linalg.lstsq(x, target, rcond=None)
    resid = target - x @ beta
    sigma2 = float(resid @ resid) / (n_obs - k)
    var_b = sigma2 * float(np.linalg.inv(xtx)[1, 1])
    if not np.isfinite(var_b) or var_b <= 0.0:
        return float("nan")
    return float(beta[1]) / float(np.sqrt(var_b))


def _bsadf(y: np.ndarray) -> float:
    """Maximum ADF t-statistic over backward-expanding start points."""
    stats = []
    for s in range(0, len(y) - MIN_OBS + 1, STEP):
        t = _adf_tstat(y[s:])
        if np.isfinite(t):
            stats.append(t)
    return max(stats) if stats else float("nan")


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "W"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for ticker in self.universe:
            closes = prices[ticker].iloc[-WINDOW:].to_numpy(dtype=float)
            if len(closes) < WINDOW or not np.all(np.isfinite(closes)) or np.any(closes <= 0.0):
                out[ticker] = 0.0
                continue
            stat = _bsadf(np.log(closes))
            on = bool(np.isfinite(stat) and stat > CRITICAL_VALUE)
            out[ticker] = SLICE if on else 0.0
        return out

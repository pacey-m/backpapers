"""Rolling Hurst herding regime: trend or reversal on SPY.

Paper: Mnif, E., Salhi, B. and Jarboui, A. (2019), "Herding behaviour and
Islamic market efficiency assessment: case of Dow Jones and Sukuk market",
International Journal of Islamic and Middle Eastern Finance and Management.
doi:10.1108/imefm-10-2018-0354
(The paper is an efficiency study; the trading rule below is our assumption.)

Rules (meta.json "rules"):
1. At each week's last session, take the last 250 daily log returns of SPY.
2. Estimate the Hurst exponent H by rescaled-range (R/S) analysis. Use
   non-overlapping block sizes n in {10, 15, 25, 50, 125, 250}. For each n,
   compute the average R/S over the blocks of length n. R/S is the range of the
   cumulative mean-adjusted returns divided by the block standard deviation.
   H is the OLS slope of log(avg R/S) on log(n).
3. If H > 0.55 (persistent, herding regime): compute the 20-session return.
   Go +100% long SPY if it is positive, otherwise -100% short.
4. If H < 0.45 (anti-persistent regime): compute the 5-session return. Go
   -100% short SPY if it is positive (fade), otherwise +100% long.
5. If 0.45 <= H <= 0.55 (efficient regime): hold cash (weight 0).
6. Weights are held until the next weekly decision.

Implementation notes
* 250 log returns need 251 closes; lookback = 260 covers them.
* For each n, the window's 250 returns are cut into floor(250/n) consecutive,
  non-overlapping blocks starting at the oldest return. Within a block the
  mean-adjusted cumulative sum is taken and R = max(cumsum) - min(cumsum);
  S is the population standard deviation (ddof=0). Blocks with S = 0 or R = 0
  are skipped; a block size with no valid blocks is dropped.
* H is the OLS slope over the remaining block sizes; with fewer than two of
  them (or any missing data), H cannot be computed and the strategy holds cash.
* H is clipped to [0, 1] only for the threshold comparison.
* The 20-session return is close[t] / close[t-20] - 1, the 5-session return
  close[t] / close[t-5] - 1. A return of exactly zero counts as "not positive".
* The target weight is sent at every weekly decision (it executes at the next
  session's close, per the engine).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
N_RETURNS = 250
BLOCK_SIZES = (10, 15, 25, 50, 125, 250)
H_HIGH = 0.55
H_LOW = 0.45
TREND_WINDOW = 20
REVERSAL_WINDOW = 5
WEIGHT = 1.0


def _hurst(returns: np.ndarray) -> float:
    """R/S Hurst exponent; NaN if it cannot be computed."""
    log_n: list[float] = []
    log_rs: list[float] = []
    for n in BLOCK_SIZES:
        ratios: list[float] = []
        for k in range(len(returns) // n):
            block = returns[k * n:(k + 1) * n]
            s = float(np.std(block))
            if not s > 0.0:
                continue
            cum = np.cumsum(block - block.mean())
            r = float(cum.max() - cum.min())
            if not r > 0.0:
                continue
            ratios.append(r / s)
        if ratios:
            log_n.append(math.log(n))
            log_rs.append(math.log(float(np.mean(ratios))))
    if len(log_n) < 2:
        return float("nan")
    x = np.asarray(log_n)
    y = np.asarray(log_rs)
    xc = x - x.mean()
    denom = float((xc ** 2).sum())
    if denom <= 0.0:
        return float("nan")
    return float((xc * (y - y.mean())).sum()) / denom


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "W"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].to_numpy(dtype=float)
        if len(close) < N_RETURNS + 1:
            return {TICKER: 0.0}
        window = close[-(N_RETURNS + 1):]
        if not np.all(np.isfinite(window)) or np.any(window <= 0.0):
            return {TICKER: 0.0}
        rets = np.diff(np.log(window))
        h = _hurst(rets)
        if not math.isfinite(h):
            return {TICKER: 0.0}
        h = min(max(h, 0.0), 1.0)

        if h > H_HIGH:
            ret = close[-1] / close[-1 - TREND_WINDOW] - 1.0
            return {TICKER: WEIGHT if ret > 0.0 else -WEIGHT}
        if h < H_LOW:
            ret = close[-1] / close[-1 - REVERSAL_WINDOW] - 1.0
            return {TICKER: -WEIGHT if ret > 0.0 else WEIGHT}
        return {TICKER: 0.0}

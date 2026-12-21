"""Hurst-exponent regime switch: trend or reversal on ETH and BTC.

Paper: Ahn, J., Yi, E. and Kim, M. (2024), "Ethereum 2.0 Hard Fork: Consensus
Change and Market Efficiency", The Journal of British Blockchain Association
7(2). doi:10.31585/jbba-7-2-(2)2024
(The paper defines no trading strategy; this rule is our own derivation.)

Rules (meta.json "rules"):
1. Universe: ETH-USD and BTC-USD. Decisions are made on the last session of
   each week (UTC calendar days) using daily closes.
2. For each coin compute daily log returns over the last 250 sessions.
3. Estimate the Hurst exponent by rescaled-range analysis. For each window size
   n in {10, 25, 50, 125, 250}, split the 250 returns into consecutive
   non-overlapping blocks of length n, starting from the most recent return and
   going backward, and drop any leftover older returns. In each block take the
   cumulative sum of deviations from the block mean, then take (max - min) of
   that cumulative sum divided by the block's population standard deviation.
   Average this R/S over the blocks for that n.
4. Regress ln(average R/S) on ln(n) by ordinary least squares over the five
   window sizes. The slope is H.
5. Trend signal: sign of the coin's 20-session return (close today versus close
   20 sessions ago).
6. If H > 0.55, target weight = +0.5 * sign(20-day return).
7. If H < 0.45, target weight = -0.5 * sign(20-day return), so fade the move.
8. If 0.45 <= H <= 0.55, target weight = 0 for that coin.
9. Each coin gets its own weight, so gross exposure is at most 1.0. The
   remainder is cash earning nothing.
10. Expected to be flat roughly 30-50% of the time per coin.

Implementation notes
* Crypto calendar: "W" decides on Sundays (UTC). lookback = 260 days covers the
  251 closes needed for 250 log returns (and the 21 closes of the 20-day return).
* A coin with fewer than 251 valid closes gets weight 0.
* Blocks with zero population standard deviation (ddof=0) are skipped. If a
  window size has no valid block, H is undefined and the coin's weight is 0.
* A zero 20-day return gives weight 0.
* The same weights are re-sent each week (the rules set a target weight at
  every weekly decision).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_RETURNS = 250
WINDOWS = (10, 25, 50, 125, 250)
TREND_DAYS = 20
H_HIGH = 0.55
H_LOW = 0.45
COIN_WEIGHT = 0.5


def hurst_rs(returns: np.ndarray) -> float:
    """Rescaled-range Hurst exponent of ``returns`` (NaN if undefined)."""
    log_n: list[float] = []
    log_rs: list[float] = []
    for n in WINDOWS:
        k = len(returns) // n
        if k == 0:
            return float("nan")
        blocks = returns[len(returns) - k * n:].reshape(k, n)
        ratios = []
        for block in blocks:
            s = float(np.std(block, ddof=0))
            if not s > 0.0:
                continue
            cum = np.cumsum(block - block.mean())
            ratios.append(float(cum.max() - cum.min()) / s)
        if not ratios:
            return float("nan")
        avg = float(np.mean(ratios))
        if not avg > 0.0:
            return float("nan")
        log_n.append(math.log(n))
        log_rs.append(math.log(avg))
    x = np.array(log_n)
    y = np.array(log_rs)
    xd = x - x.mean()
    return float((xd * (y - y.mean())).sum() / (xd ** 2).sum())


class Strategy(BaseStrategy):
    universe = ["ETH-USD", "BTC-USD"]
    rebalance = "W"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            close = prices[t].dropna()
            close = close[close > 0]
            if len(close) < N_RETURNS + 1:
                out[t] = 0.0
                continue
            values = close.to_numpy(dtype=float)
            rets = np.diff(np.log(values[-(N_RETURNS + 1):]))
            h = hurst_rs(rets)
            trend = values[-1] / values[-1 - TREND_DAYS] - 1.0
            sign = 1.0 if trend > 0 else (-1.0 if trend < 0 else 0.0)
            if not math.isfinite(h):
                w = 0.0
            elif h > H_HIGH:
                w = COIN_WEIGHT * sign
            elif h < H_LOW:
                w = -COIN_WEIGHT * sign
            else:
                w = 0.0
            out[t] = float(w)
        return out

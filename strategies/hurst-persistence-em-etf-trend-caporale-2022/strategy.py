"""Hurst-gated trend following on emerging-market ETFs.

Paper: Caporale, G. M., Gil-Alana, L. A., Plastun, A. and Makarenko, I. (2022),
"Persistence in ESG and conventional stock market indices", Journal of
Economics and Finance 46, 678-703. doi:10.1007/s12197-022-09580-0
(The paper has no trading rule; this one is built from its persistence finding.)

Rules (meta.json "rules"):
1. Universe: EEM, FXI, INDA, EZA, EWZ. Each ETF gets a slot of 20% of NAV.
2. Rebalance on the last session of each week.
3. For each ETF, take the last 250 daily log returns and estimate the R/S Hurst
   exponent: for each block size n in {10, 25, 50, 125}, split the 250 returns
   into floor(250/n) contiguous non-overlapping blocks (taken from the most
   recent return backwards).
4. For each block compute the cumulative sum of deviations from the block mean,
   the range (max minus min) and the block's population standard deviation,
   then R/S = range / std. Skip blocks with zero std.
5. Average R/S across the blocks for each n, then fit an OLS regression of
   log(avg R/S) on log(n) over the four n values. The slope is H.
6. Compute the trend signal as the 60-session total return of the ETF.
7. If H > 0.55 and the 60-session return is positive, target weight is +0.20.
   If H > 0.55 and the return is negative, target weight is -0.20. If H <= 0.55,
   target weight is 0 (cash). The remaining capital stays in cash.
8. Total gross exposure is at most 1.0. Expect the strategy to be flat in a
   substantial share of slots, whenever H is at or below 0.55.

Implementation notes
* Log returns of adjusted closes. 250 is divisible by every block size, so the
  blocks (25/10/5/2) cover the 250 returns exactly; any trimming would drop the
  oldest returns.
* The range is max minus min of the cumulative deviation series itself (no
  leading zero added), the simplest reading of rule 4.
* An ETF with fewer than 251 valid closes, a block size whose blocks all have
  zero std, a non-finite H, or a 60-session return of exactly zero gets weight 0.
* Gross exposure is at most 5 x 0.20 = 1.0 by construction.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLOT = 0.20
HURST_WINDOW = 250
BLOCK_SIZES = (10, 25, 50, 125)
HURST_THRESHOLD = 0.55
TREND_LOOKBACK = 60


def _hurst_rs(returns: np.ndarray) -> float:
    """R/S Hurst exponent of a return series; NaN if it cannot be estimated."""
    log_n: list[float] = []
    log_rs: list[float] = []
    total = len(returns)
    for n in BLOCK_SIZES:
        k = total // n
        if k < 1:
            return float("nan")
        usable = returns[total - k * n:]  # trim oldest, blocks end at latest
        ratios: list[float] = []
        for b in range(k):
            block = usable[b * n:(b + 1) * n]
            std = float(np.std(block))  # population std (ddof=0)
            if not std > 0.0:
                continue
            dev = np.cumsum(block - block.mean())
            ratios.append(float(dev.max() - dev.min()) / std)
        if not ratios:
            return float("nan")
        avg = float(np.mean(ratios))
        if not avg > 0.0:
            return float("nan")
        log_n.append(math.log(n))
        log_rs.append(math.log(avg))
    x = np.array(log_n)
    y = np.array(log_rs)
    xm = x - x.mean()
    return float((xm * (y - y.mean())).sum() / (xm ** 2).sum())


class Strategy(BaseStrategy):
    universe = ["EEM", "FXI", "INDA", "EZA", "EWZ"]
    rebalance = "W"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            close = prices[t].dropna()
            if len(close) < HURST_WINDOW + 1 or (close <= 0).any():
                out[t] = 0.0
                continue
            log_ret = np.diff(np.log(close.to_numpy(dtype=float)))[-HURST_WINDOW:]
            h = _hurst_rs(log_ret)
            trend = float(close.iloc[-1] / close.iloc[-1 - TREND_LOOKBACK] - 1.0)
            if not (math.isfinite(h) and math.isfinite(trend)) or h <= HURST_THRESHOLD:
                out[t] = 0.0
            elif trend > 0.0:
                out[t] = SLOT
            elif trend < 0.0:
                out[t] = -SLOT
            else:
                out[t] = 0.0
        return out

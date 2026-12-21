"""Bitcoin Hurst-exponent persistence switch.

Paper: Pathiranage, H. S. K., Xiao, H. and Li, W. (2020), "The inefficiencies
of bitcoins in developing countries", Applied Economics Letters.
doi:10.1080/13504851.2020.1757610
(The paper tests market efficiency and gives no trading rule. The rule below
is the library's own derivation; see meta.json "replication".)

Rules (meta.json "rules"):
1. Each day (UTC close), take the last 256 daily BTC-USD log returns.
2. Compute the R/S Hurst exponent. For each block size n in {8,16,32,64,128},
   split the 256 returns into non-overlapping blocks of length n, counting
   from the most recent return backwards.
3. In each block, compute the cumulative sum of demeaned returns, then
   R = max minus min of that sum and S = the block's standard deviation
   (ddof 0). Skip blocks with S = 0.
4. Average R/S over the blocks for each n. H is the slope of an OLS
   regression of log(average R/S) on log(n).
5. Compute the 20-day return as close[t]/close[t-20]-1 and its sign s.
6. If H > 0.55, target weight = +1 * s (trend following).
7. If H < 0.45, target weight = -1 * s (reversal).
8. Otherwise target weight = 0 (flat).
9. Weights are in {-1, 0, +1} of NAV. Cash earns nothing.

Implementation notes
* 256 log returns need 257 closes; lookback = 260 days (crypto calendar) and
  only the last 257 closes are used.
* A block size counts as valid if at least one of its blocks has S > 0. With
  fewer than 2 valid block sizes the regression is undefined: stay flat.
* If the 20-day return is exactly zero, s = 0 and the target is flat.
* Trade only when the target changes: the current position is read from the
  sign of ctx.holdings["BTC-USD"] (weights drift between trades). If the
  target sign equals the held sign, return None (no trade, no re-sizing).
* If the history is too short or contains non-finite values, the target is flat.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
N_RETURNS = 256
BLOCK_SIZES = (8, 16, 32, 64, 128)
MOM_DAYS = 20
H_TREND = 0.55
H_REVERT = 0.45
MIN_VALID_SIZES = 2


def hurst_rs(returns: np.ndarray) -> float | None:
    """R/S Hurst exponent of ``returns``; None if fewer than 2 valid block sizes."""
    log_n: list[float] = []
    log_rs: list[float] = []
    total = len(returns)
    for n in BLOCK_SIZES:
        k = total // n
        if k < 1:
            continue
        blocks = returns[total - k * n:].reshape(k, n)
        ratios = []
        for block in blocks:
            s = float(np.std(block, ddof=0))
            if s <= 0.0:
                continue
            cum = np.cumsum(block - block.mean())
            r = float(cum.max() - cum.min())
            ratios.append(r / s)
        if not ratios:
            continue
        avg = float(np.mean(ratios))
        if avg <= 0.0 or not math.isfinite(avg):
            continue
        log_n.append(math.log(n))
        log_rs.append(math.log(avg))
    if len(log_n) < MIN_VALID_SIZES:
        return None
    x = np.asarray(log_n)
    y = np.asarray(log_rs)
    xc = x - x.mean()
    return float((xc * (y - y.mean())).sum() / (xc ** 2).sum())


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = 260

    def _target(self, close: pd.Series) -> float:
        close = close.iloc[-(N_RETURNS + 1):]
        values = close.to_numpy(dtype=float)
        if len(values) < N_RETURNS + 1 or not np.all(np.isfinite(values)) or np.any(values <= 0.0):
            return 0.0
        returns = np.diff(np.log(values))
        h = hurst_rs(returns)
        if h is None or not math.isfinite(h):
            return 0.0
        mom = values[-1] / values[-1 - MOM_DAYS] - 1.0
        s = float(np.sign(mom))
        if h > H_TREND:
            return 1.0 * s
        if h < H_REVERT:
            return -1.0 * s
        return 0.0

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = self._target(prices[TICKER])
        held = float(ctx.holdings.get(TICKER, 0.0))
        held_sign = float(np.sign(held))
        if target == held_sign:
            return None
        return {TICKER: float(target)}

"""Cross-sectional jump return long-short in S&P 500 stocks.

Paper: Jiang, G. J. and Yao, T. (2013), "Stock Price Jumps and Cross-Sectional
Return Predictability", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109013000513

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time), using
   adjusted daily closes. Rebalance at the last session of each month.
2. For each stock, compute daily simple returns over the last 250 sessions.
3. Jump detection: for each day t in the window, compute the local scale
   s_t = sqrt(pi/2) * mean(|r|) over the 60 sessions before t, excluding t.
   Day t is a jump day if |r_t| / s_t > 4.
4. Jump return of a stock = the sum of r_t over its jump days in the last 250
   sessions (0 if none). Drop stocks lacking at least 240 valid returns.
5. Rank the stocks on jump return. Go long the top decile and short the bottom
   decile, equal weighted. Each side has a total weight of 1.0, so gross
   exposure is 2.0 and the portfolio is dollar neutral.
6. If fewer than 20 stocks have a nonzero jump return, hold no position
   (weights 0). Stocks with a zero jump return are eligible only for the
   middle ranks.

Implementation notes
* Returns are close-to-close simple returns, P_t / P_{t-1} - 1; a missing or
  non-finite price gives a missing return.
* The scale s_t needs all 60 returns before t (rolling mean with
  min_periods = 60) and must be > 0. A "valid return" is a day in the 250-day
  window with a return and a valid scale, i.e. a day on which the jump test can
  be run. Stocks with fewer than 240 such days are dropped (this also drops
  recent listings, which lack the 60-day scale history).
* lookback = 320 sessions: 250 window returns + 60 prior returns for the scale
  = 310 returns = 311 prices, plus a small margin.
* Decile size k = floor(number of eligible stocks / 10). The long side is the
  k largest jump returns among stocks with a positive jump return, the short
  side the k smallest among stocks with a negative one (so zero-jump stocks
  never enter either side, per rule 6). If a side has fewer than k candidates
  it holds only those. If either side is empty the portfolio cannot be dollar
  neutral, so nothing is held (simplest reading).
* Ties are broken by ticker (alphabetical) via a stable sort.
* Each side's weights are scaled by (1 - 1e-9) so float rounding never pushes
  gross exposure above the engine's 2.0 cap; this is economically negligible.
* The engine's forced first decision is not a month-end; the same rule is
  applied to the latest close there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250
SCALE_WINDOW = 60
JUMP_THRESHOLD = 4.0
MIN_VALID = 240
MIN_NONZERO = 20
DECILE = 10
SIDE_WEIGHT = 1.0
SAFETY = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 320

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        raw = prices / prices.shift(1) - 1.0
        returns = raw.where(np.isfinite(raw))

        scale = (
            returns.abs().shift(1).rolling(SCALE_WINDOW, min_periods=SCALE_WINDOW).mean()
            * math.sqrt(math.pi / 2.0)
        )

        r_win = returns.iloc[-WINDOW:]
        s_win = scale.iloc[-WINDOW:]
        valid = r_win.notna() & s_win.notna() & (s_win > 0.0)

        ratio = r_win.abs() / s_win.where(valid)
        is_jump = valid & (ratio > JUMP_THRESHOLD)
        jump_ret = r_win.where(is_jump, 0.0).sum()
        n_valid = valid.sum()

        eligible = jump_ret[n_valid >= MIN_VALID].sort_index()
        if int((eligible != 0.0).sum()) < MIN_NONZERO:
            return {}

        k = len(eligible) // DECILE
        if k == 0:
            return {}

        positive = eligible[eligible > 0.0]
        negative = eligible[eligible < 0.0]
        longs = positive.sort_values(ascending=False, kind="mergesort").index[:k]
        shorts = negative.sort_values(ascending=True, kind="mergesort").index[:k]
        if len(longs) == 0 or len(shorts) == 0:
            return {}

        w_long = SIDE_WEIGHT * SAFETY / len(longs)
        w_short = SIDE_WEIGHT * SAFETY / len(shorts)
        out: dict[str, float] = {str(t): float(w_long) for t in longs}
        for t in shorts:
            out[str(t)] = float(-w_short)
        return out

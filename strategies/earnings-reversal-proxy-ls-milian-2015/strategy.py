"""Prior earnings-jump reversal into the next announcement (price proxy, long-short S&P 500).

Paper: Milian, J. A. (2015), "Unsophisticated Arbitrageurs and Market Efficiency:
Overreacting to a History of Underreaction?", Journal of Accounting Research.
doi:10.1111/1475-679x.12070

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, plus SPY for the benchmark
   return. Rebalance on the last session of each week.
2. Daily abnormal return AR = stock daily close-to-close return minus SPY daily return.
3. For each stock, consider sessions whose age (sessions before the decision date)
   lies between 53 and 73 inclusive. Proxy event day e = the session in that window
   with the largest |AR|, requiring e to have a session before and after it.
4. Signal S = sum of AR on days e-1, e and e+1 (three-day abnormal return around
   the proxy earnings day). Stocks lacking enough history are excluded.
5. Rank stocks cross-sectionally by S. Go long the lowest decile (most negative S)
   with total weight +0.5 equal-weighted, and short the highest decile with total
   weight -0.5 equal-weighted. Gross exposure is 1.0, and the rest is cash.
6. Positions are re-formed every week. Because the window slides, each stock is
   held roughly while its next announcement is expected, and exits once the proxy
   event moves out of the window.

Implementation notes
* Age 0 is the decision date (last row of ``prices``). AR at age a uses the closes
  at ages a and a+1, so ages 52..74 (the window plus one neighbour on each side)
  need prices back to age 75: at least 76 rows. lookback = 100.
* "Enough history" = a finite AR on every session of ages 52..74 (and SPY too).
* Ties in |AR| pick the earliest session in time (numpy argmax); ties in S are
  broken by ticker, so the result is deterministic.
* Decile size k = max(1, round(n * 0.1)) with round-half-up, n = number of
  stocks with a valid signal. If 2k > n (too few stocks to form distinct long
  and short legs) the portfolio is flat. With ~500 members this never binds.
* SPY is used only for the abnormal returns and is never traded.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BENCH = "SPY"
AGE_MIN = 53
AGE_MAX = 73
DECILE = 0.10
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "W"
    lookback = 100

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        need_rows = AGE_MAX + 3  # ages 0..AGE_MAX+2 (AR at age 74 needs price at 75)
        if BENCH not in prices.columns or len(prices) < need_rows:
            return {}

        rets = prices / prices.shift(1) - 1.0
        stocks = [c for c in prices.columns if c != BENCH]
        ar = rets[stocks].sub(rets[BENCH], axis=0)

        # Rows for ages AGE_MAX+1 .. AGE_MIN-1, oldest first (row -1 is age 0).
        window = ar.iloc[-(AGE_MAX + 2):-(AGE_MIN - 1)]
        vals_all = window.to_numpy(dtype=float)
        valid = np.isfinite(vals_all).all(axis=0)
        if not valid.any():
            return {}
        tickers = [t for t, ok in zip(stocks, valid) if ok]
        vals = vals_all[:, valid]

        core = np.abs(vals[1:-1, :])            # ages AGE_MAX .. AGE_MIN
        idx = core.argmax(axis=0)               # position in core; row idx+1 in vals
        cols = np.arange(vals.shape[1])
        signal = vals[idx, cols] + vals[idx + 1, cols] + vals[idx + 2, cols]

        ranked = sorted(
            (float(s), t) for s, t in zip(signal, tickers) if math.isfinite(float(s))
        )
        n = len(ranked)
        k = max(1, int(math.floor(n * DECILE + 0.5)))
        if 2 * k > n:
            return {}

        out: dict[str, float] = {}
        for _, t in ranked[:k]:
            out[t] = LEG_WEIGHT / k
        for _, t in ranked[-k:]:
            out[t] = -LEG_WEIGHT / k
        return out

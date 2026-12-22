"""12-1 price momentum decile long-short on the S&P 500 (Quant Meltdown factor).

Paper: Khandani, A. E. and Lo, A. W. (2010), "What happened to the quants in
August 2007? Evidence from factors and transactions data", Journal of
Financial Markets. doi:10.1016/j.finmar.2010.07.005

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date (point-in-time), using
   adjusted daily closes.
2. Decision date: the last trading session of each month.
3. Signal for each stock: close at 21 sessions before the decision date divided
   by close at 252 sessions before the decision date, minus 1 (12-month return
   skipping the most recent month). Skip stocks with missing prices over this
   window.
4. Rank the valid stocks by the signal. Long the top 10% (decile) and short the
   bottom 10%, with at least 1 stock per side.
5. Weights: equal within each leg, +0.5 total on the long leg and -0.5 total on
   the short leg (gross exposure 1, dollar neutral, no cash needed).
6. Hold until the next month-end, then recompute the ranking and rebalance fully.

Implementation notes
* Positions by row: the decision date is row -1, so t-21 is row -22 and t-252
  is row -253. lookback = 260 sessions covers this.
* "Missing prices over this window" is read as: any NaN (or non-positive) close
  between t-252 and t-21 inclusive excludes the stock. This also covers a NaN
  at either endpoint.
* Decile size k = max(1, floor(0.1 * N)) for N valid stocks. Ties in the signal
  are broken deterministically by ticker. If fewer than 2 stocks are valid,
  the portfolio is flat.
* The engine's forced first decision is not a month-end; the same rule is
  applied there with that session as t.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21
FORMATION = 252
DECILE = 0.10
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        window = prices.iloc[-(FORMATION + 1):-SKIP]
        valid = window.notna().all() & (window > 0).all()
        tickers = [str(c) for c in prices.columns[valid.to_numpy()]]
        if len(tickers) < 2:
            return {}

        start = window.iloc[0]
        end = window.iloc[-1]
        signal = {t: float(end[t] / start[t] - 1.0) for t in tickers}
        signal = {t: s for t, s in signal.items() if math.isfinite(s)}
        n = len(signal)
        if n < 2:
            return {}

        ranked = sorted(signal, key=lambda t: (signal[t], t))  # ascending
        k = max(1, int(math.floor(DECILE * n)))
        losers = ranked[:k]
        winners = ranked[-k:]

        out: dict[str, float] = {}
        for t in winners:
            out[t] = LEG_WEIGHT / k
        for t in losers:
            out[t] = -LEG_WEIGHT / k
        return out

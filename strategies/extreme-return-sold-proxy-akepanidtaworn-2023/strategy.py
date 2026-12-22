"""Extreme-return stocks (institutional selling heuristic proxy), SPY-hedged.

Paper: Akepanidtaworn, K., Di Mascio, R., Imas, A. and Schmidt, L. (2023),
"Selling Fast and Buying Slow: Heuristics and Trading Performance of
Institutional Investors", The Journal of Finance. doi:10.1111/jofi.13271

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time).
2. At each month-end, compute each stock's trailing 63-session return from
   adjusted closes. Drop stocks with missing data.
3. Rank stocks by this return. Select the top decile and the bottom decile
   (the extremes, about 10% of the cross-section each).
4. Give each selected stock an equal long weight so the long book totals +1.0
   (half the weight to each tail, split equally within the tail).
5. Hold SPY short at -1.0 as a market hedge. Gross exposure is 2.0.
6. Hold until the next month-end, then recompute the selection and weights.
   Trades execute at the next session's close.

Implementation notes
* SPY is the hedge only and is never ranked.
* The 63-session return is close[t] / close[t-63] - 1, so 64 rows are needed.
  "Missing data" is read as any NaN (or non-positive price) in those last 64
  rows; such stocks are dropped.
* Each tail holds k = floor(N / 10) stocks, where N is the number of valid
  stocks. Both tails have the same size, so "equal weight per stock" and "half
  the book to each tail" coincide: each stock gets 0.5 / k.
* If fewer than 50 stocks have valid history, the strategy holds cash (no SPY
  short either), as specified in the extraction notes.
* Ties in the ranking are broken by ticker so the selection is deterministic.
* The engine's forced first decision is not a month-end; the same rule applies
  there using the latest close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RET_WINDOW = 63
HEDGE = "SPY"
LONG_BOOK = 1.0
HEDGE_WEIGHT = -1.0
DECILE = 10
MIN_STOCKS = 50


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < RET_WINDOW + 1:
            return {}
        stocks = [c for c in prices.columns if c != HEDGE]
        window = prices[stocks].iloc[-(RET_WINDOW + 1):]
        valid = window.notna().all() & (window > 0).all()
        window = window.loc[:, valid]
        if window.shape[1] < MIN_STOCKS:
            return {}

        ret = window.iloc[-1] / window.iloc[0] - 1.0
        ranked = (
            pd.DataFrame({"ticker": ret.index.astype(str), "ret": ret.to_numpy()})
            .sort_values(["ret", "ticker"], kind="mergesort")
        )
        k = len(ranked) // DECILE
        if k < 1:
            return {}
        bottom = ranked["ticker"].iloc[:k].tolist()
        top = ranked["ticker"].iloc[-k:].tolist()

        w = float(LONG_BOOK / (2 * k))
        out: dict[str, float] = {t: w for t in bottom + top}
        out[HEDGE] = float(HEDGE_WEIGHT)
        return out

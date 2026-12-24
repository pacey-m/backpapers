"""Inherited Losers: momentum decile long-short proxy.

Paper: Jin, L. and Scherbina, A. D. (2011), "Inheriting Losers", Review of
Financial Studies 24(3). doi:10.1093/rfs/hhq084

Rules (meta.json "rules"):
1. At each month-end, take the current S&P 500 members that have at least 253
   sessions of adjusted closes.
2. Compute each stock's 12-1 momentum: close at the last session of month t-1
   divided by the close 252 sessions earlier, minus 1. In sessions, this is
   close[-22] / close[-253] - 1.
3. Rank the stocks by momentum and form deciles.
4. Go long the top decile with equal weights summing to +1.0.
5. Go short the bottom decile with equal weights summing to -1.0, so gross
   exposure is 2.
6. Hold until the next month-end rebalance. All other stocks get weight 0.

Implementation notes
* rebalance = "M": the engine calls weights on the last session of each month.
  The one forced initial decision, which is usually not a month-end, uses the
  same session offsets.
* "At least 253 sessions of adjusted closes" means that all of the last 253 rows
  of the window are priced and positive. Stocks that listed inside the window are
  skipped.
* Decile size is max(1, floor(N / 10)), where N is the number of eligible stocks.
  This follows the extraction notes.
* Following the extraction notes, the rebalance is skipped (None, so positions are
  kept) when fewer than 50 stocks have full history. With the point-in-time S&P
  500 this should not happen.
* Ties in momentum are broken by ticker, so the ranking is deterministic.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 253        # sessions of closes required
SKIP = 22            # close[-22] is the last session of month t-1
MIN_STOCKS = 50      # extraction notes: skip the rebalance below this
LONG_GROSS = 1.0
SHORT_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < HISTORY:
            return None
        window = prices.iloc[-HISTORY:]
        full = window.notna().all() & (window > 0).all()
        eligible = window.loc[:, full]
        n = eligible.shape[1]
        if n < MIN_STOCKS:
            return None

        momentum = eligible.iloc[-SKIP] / eligible.iloc[0] - 1.0
        ranked = (
            pd.DataFrame({"mom": momentum.astype(float), "ticker": momentum.index})
            .sort_values(["mom", "ticker"], ascending=[True, True])
        )
        k = max(1, n // 10)
        losers = list(ranked["ticker"].iloc[:k])
        winners = list(ranked["ticker"].iloc[-k:])

        out: dict[str, float] = {}
        for t in losers:
            out[str(t)] = -SHORT_GROSS / k
        for t in winners:
            out[str(t)] = LONG_GROSS / k
        return out

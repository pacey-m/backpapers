"""Momentum gated by market-state persistence.

Paper: Asem, E. and Tian, G. Y. (2010), "Market Dynamics and Momentum Profits",
Journal of Financial and Quantitative Analysis. doi:10.1017/s0022109010000542

Rules (meta.json "rules"):
1. Decide at each month-end (last session of the month) using adjusted closes.
2. Market state: compute SPY's return over the last 252 sessions (long state,
   UP if > 0, DOWN otherwise). Compute SPY's return over the last 21 sessions
   (recent state, UP if > 0, DOWN otherwise).
3. If the long state and the recent state differ (a likely transition), hold no
   positions (all weights 0).
4. If they are the same, rank current S&P 500 members by their return from 252
   sessions ago to 21 sessions ago (12-1 momentum). Drop stocks with missing
   data in that window.
5. Go long the top decile, equally weighted, with total long weight 0.5. Go
   short the bottom decile, equally weighted, with total short weight -0.5.
   Gross exposure is 1.0.
6. SPY always has weight 0. Cash earns nothing.
7. The strategy is expected to be flat roughly 25-35% of months.

Implementation notes
* "Return over the last N sessions" = close[t] / close[t-N] - 1, so the 252-session
  return uses the last 253 rows. 12-1 momentum = close[t-21] / close[t-252] - 1.
* A stock enters the ranking only with a complete price history over the last
  253 rows (the full 252-session window, per the extraction notes). If fewer
  than 50 stocks qualify, the portfolio is flat.
* Decile size is floor(N / 10), at least 1. Ties are broken by ticker so the
  result is deterministic.
* If SPY's state cannot be computed (missing prices or too short a window), the
  portfolio is flat. Being flat returns an empty dict, which closes every
  position.
* The engine's forced first decision is not a month-end; the same rules apply
  to the latest close there.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
LONG_WINDOW = 252
RECENT_WINDOW = 21
MIN_STOCKS = 50
SIDE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LONG_WINDOW + 1 or MARKET not in prices.columns:
            return {}
        window = prices.iloc[-(LONG_WINDOW + 1):]

        spy = window[MARKET]
        if spy.isna().any() or (spy <= 0).any():
            return {}
        long_up = float(spy.iloc[-1]) / float(spy.iloc[0]) - 1.0 > 0.0
        recent_up = float(spy.iloc[-1]) / float(spy.iloc[-(RECENT_WINDOW + 1)]) - 1.0 > 0.0
        if long_up != recent_up:
            return {}

        stocks = window.drop(columns=[MARKET])
        complete = stocks.columns[stocks.notna().all() & (stocks > 0).all()]
        stocks = stocks[complete]
        n = len(complete)
        if n < MIN_STOCKS:
            return {}

        mom = stocks.iloc[-(RECENT_WINDOW + 1)] / stocks.iloc[0] - 1.0
        table = pd.DataFrame({"mom": mom.to_numpy(), "ticker": list(complete)})
        k = max(n // 10, 1)
        longs = table.sort_values(["mom", "ticker"], ascending=[False, True])["ticker"].iloc[:k]
        shorts = table.sort_values(["mom", "ticker"], ascending=[True, True])["ticker"].iloc[:k]

        out: dict[str, float] = {MARKET: 0.0}
        for t in longs:
            out[str(t)] = SIDE_WEIGHT / k
        for t in shorts:
            out[str(t)] = -SIDE_WEIGHT / k
        return out

"""Long-formation contrarian winner/loser portfolios on the S&P 500.

Paper: Hsieh, H.-H. and Hodnett, K. (2011), "Tests of the Overreaction
Hypothesis and the Timing of Mean Reversals on the JSE Securities Exchange
(JSE): the Case of South Africa", Journal of Applied Finance and Banking.
https://www.econstor.eu/bitstream/10419/49035/1/665966563.pdf

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, using adjusted daily closes.
2. At each month-end, compute each stock's cumulative return over the previous
   480 sessions (about 24 months), skipping the most recent 21 sessions (return
   from t-480 to t-21). Drop stocks with missing data in the window.
3. Rank stocks by this return. Losers are the bottom 20% (quintile) and winners
   the top 20%.
4. Go long losers with equal weights summing to +0.5 and short winners with
   equal weights summing to -0.5 (gross exposure 1, roughly dollar neutral).
5. Hold for one month, then re-form at the next month-end. Cash earns nothing.

Implementation notes
* The last row of ``prices`` is t, so t-21 is ``iloc[-22]`` and t-480 is
  ``iloc[-481]``; lookback = 481 rows, the minimum needed (index-universe prices
  start in 2016, so the lookback must stay below about 500).
* "Missing data in the window" means any NaN close from t-480 to t-21
  inclusive; such stocks are dropped. Stocks with a non-positive start price
  are also dropped (the return is undefined).
* Each leg holds floor(N / 5) stocks, N = number of stocks with a valid return.
  If that is zero, or the window is short, the portfolio is all cash.
* Ties are broken deterministically by ticker (stable sort on a ticker-sorted
  series).
* The extraction notes mention holding cash if fewer than 50 stocks qualify;
  that guard is not in the rules, so it is not applied (with ~500 members it
  would never bind).
* The engine's forced first decision (not a month-end) is treated like a
  month-end.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 480
SKIP = 21
QUANTILE = 0.20
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = FORMATION + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < FORMATION + 1:
            return {}
        window = prices.iloc[-(FORMATION + 1):-SKIP]  # rows t-480 .. t-21
        complete = window.columns[window.notna().all()]
        start = window[complete].iloc[0]
        end = window[complete].iloc[-1]
        valid = start > 0.0
        ret = (end[valid] / start[valid] - 1.0).dropna()
        ret = ret[ret.abs() < float("inf")]

        k = int(len(ret) * QUANTILE)
        if k == 0:
            return {}
        ranked = ret.sort_index().sort_values(kind="mergesort")
        losers = ranked.index[:k]
        winners = ranked.index[-k:]

        w: dict[str, float] = {}
        for t in losers:
            w[str(t)] = LEG_WEIGHT / k
        for t in winners:
            w[str(t)] = -LEG_WEIGHT / k
        return w

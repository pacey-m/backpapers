"""6/6 price momentum long-short on S&P 500 stocks.

Paper: Sehgal, S., Subramaniam, S. and Porteu de la Morandiere, L. (2012),
"A Search for Rational Sources of Stock Return Anomalies: Evidence from India",
International Journal of Economics and Finance 4(4), 121-134.
doi:10.5539/ijef.v4n4p121

Rules (meta.json "rules"):
1. Decision dates are month-ends, but the portfolio is changed only at the last
   session of June and of December (a 6-month holding period); in other months
   return no change.
2. On a decision date, take the S&P 500 members on that date and compute each
   stock's total return over the previous 126 sessions (about 6 months), up to
   and including the decision date. Do not skip the most recent month.
3. Drop stocks with missing prices in the window. Rank the rest and form
   quintiles.
4. Go long the top quintile (winners, P5) with equal weights summing to +0.5 and
   short the bottom quintile (losers, P1) with equal weights summing to -0.5, so
   gross exposure is 1.0 and net exposure is 0.
5. Hold these weights until the next decision date, then re-rank and rebalance
   fully.

Implementation notes
* The 126-session return is close[t] / close[t-126] - 1 on adjusted closes, so
  127 rows are needed; a stock with any NaN in those 127 rows is dropped.
* Quintile size is floor(n / 5) of the valid stocks. Ties in the ranking are
  broken deterministically by ticker.
* A trade happens only when ctx.is_month_end is true and the month is June or
  December. The engine's forced first decision (late December 2017) is not a
  month-end, so it returns no change and the strategy stays in cash until the
  first June/December month-end (simplest reading of rule 1).
* Between rebalances the weights drift with prices (no re-normalisation).
  Stocks that leave the index are sold by the engine at the next decision.
* If fewer than 5 stocks are valid, the portfolio is closed (no positions).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 126
REBALANCE_MONTHS = (6, 12)
SIDE_WEIGHT = 0.5
N_QUANTILES = 5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 130

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if not (ctx.is_month_end and ctx.date.month in REBALANCE_MONTHS):
            return None
        if len(prices) < FORMATION + 1:
            return None

        window = prices.iloc[-(FORMATION + 1):]
        valid = window.columns[window.notna().all(axis=0).to_numpy()]
        start = window[valid].iloc[0]
        end = window[valid].iloc[-1]
        ok = start > 0
        rets = (end[ok] / start[ok] - 1.0).dropna()

        q = len(rets) // N_QUANTILES
        if q == 0:
            return {}

        ranked = sorted(rets.items(), key=lambda kv: (float(kv[1]), str(kv[0])))
        losers = [t for t, _ in ranked[:q]]
        winners = [t for t, _ in ranked[-q:]]

        w = SIDE_WEIGHT / q
        out: dict[str, float] = {str(t): float(w) for t in winners}
        for t in losers:
            out[str(t)] = float(-w)
        return out

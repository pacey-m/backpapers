"""China Equity ETF 12-Month Winner-Minus-Loser Persistence Proxy.

Paper: Rao, Z.-u.-R., Tauni, M. Z., Iqbal, A. and Umar, M. (2017), "Emerging
market mutual fund performance: evidence for China", Journal of Asia Business
Studies. doi:10.1108/jabs-10-2015-0176

Rules (meta.json "rules"):
1. Universe: FXI, MCHI, GXC, ASHR, CQQQ, KWEB, PGJ, ECNS.
2. The strategy is evaluated at every month-end, but it only changes positions
   at the last session of December. In all other months it returns no change
   and keeps the existing weights.
3. On a December decision date, compute each ETF's total return over the past
   252 sessions using adjusted closes. Skip any ETF with insufficient history.
4. Rank the ETFs by that return. Go long the top 3 at +1/6 each (total +0.5).
   Go short the bottom 3 at -1/6 each (total -0.5). The remaining ETFs get
   weight 0.
5. Hold these weights unchanged until the next December rebalance. Gross
   exposure is 1.0 and net exposure is 0.

Implementation notes
* A December decision is a decision date that is both a month-end and in
  December. Every other decision (including the engine's forced first decision,
  which is not a month-end) returns None, so the portfolio sits in cash until
  the first December rebalance and then keeps its weights (drifting with
  prices) for twelve months.
* The 252-session return is close[t] / close[t-252] - 1, so lookback = 253
  rows. An ETF is skipped if it lacks 253 rows or has a NaN/non-positive price
  at either end of the window.
* Following the extraction notes: if fewer than 6 ETFs have a valid return, a
  long-short book of 3 + 3 cannot be formed, so the strategy holds cash ({}).
* Ties in the ranking are broken alphabetically by ticker (deterministic).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 252
N_SIDE = 3
LEG_WEIGHT = 1.0 / 6.0
REBALANCE_MONTH = 12


class Strategy(BaseStrategy):
    universe = ["FXI", "MCHI", "GXC", "ASHR", "CQQQ", "KWEB", "PGJ", "ECNS"]
    rebalance = "M"
    lookback = FORMATION + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if not (ctx.is_month_end and ctx.date.month == REBALANCE_MONTH):
            return None
        if len(prices) < FORMATION + 1:
            return {}

        returns: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                continue
            start = float(prices[t].iloc[-(FORMATION + 1)])
            end = float(prices[t].iloc[-1])
            if math.isfinite(start) and math.isfinite(end) and start > 0.0 and end > 0.0:
                returns[t] = end / start - 1.0

        if len(returns) < 2 * N_SIDE:
            return {}

        ranked = sorted(returns, key=lambda t: (-returns[t], t))
        longs = set(ranked[:N_SIDE])
        shorts = set(ranked[-N_SIDE:])
        out: dict[str, float] = {}
        for t in self.universe:
            if t in longs:
                out[t] = LEG_WEIGHT
            elif t in shorts:
                out[t] = -LEG_WEIGHT
            else:
                out[t] = 0.0
        return out

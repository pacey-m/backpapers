"""Timing equity factors by their relative valuation.

Paper: Moore, H. (2017), "Practical Applications of Factors Timing Factors"
(a summary of Wai Lee's article "Factors Timing Factors"), Practical
Applications 5(3). doi:10.3905/pa.2018.5.3.245

Rules (meta.json "rules"):
1. The universe is five factor ETFs: USMV, QUAL, MTUM, VLUE and IWM.
2. Rebalance on the last session of each month, using adjusted daily closes up
   to and including that session.
3. For each ETF, compute its trailing return over the past 630 sessions:
   today's close divided by the close 630 sessions earlier, minus 1.
4. The valuation score is the negative of that return, so the worst past
   performer counts as the cheapest and the best as the most expensive. Ranking
   on raw returns gives the same order as ranking on returns relative to the
   market.
5. Rank the five ETFs by the score. Hold +50% of NAV in each of the two
   cheapest (lowest trailing return) and -50% of NAV in each of the two most
   expensive (highest trailing return). The middle ETF has zero weight.
6. The portfolio is therefore dollar neutral with 200% gross exposure. No
   volatility scaling is applied.
7. If any of the five ETFs lacks 631 sessions of closes, hold no positions.

Implementation notes
* lookback = 631 rows: today's close and the close 630 sessions earlier.
* "Lacks 631 sessions of closes" means fewer than 631 rows, or any missing close
  among them for any of the five ETFs. All weights are then zero.
* Ties in trailing return are broken by the order of the instruments list
  (stable sort): the ETF listed first counts as the cheaper one.
* The engine's one forced initial decision is not a month-end; the same
  calculation is applied to the closes available on that date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["USMV", "QUAL", "MTUM", "VLUE", "IWM"]
RETURN_SESSIONS = 630
N_SIDE = 2
LEG_WEIGHT = 0.50


class Strategy(BaseStrategy):
    universe = ["USMV", "QUAL", "MTUM", "VLUE", "IWM"]
    rebalance = "M"
    lookback = RETURN_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in TICKERS}
        if len(prices) < RETURN_SESSIONS + 1:
            return flat
        window = prices[TICKERS].iloc[-(RETURN_SESSIONS + 1):]
        if window.isna().to_numpy().any():
            return flat

        trailing = window.iloc[-1] / window.iloc[0] - 1.0
        # Ascending trailing return = descending valuation score (cheapest first).
        ranked = sorted(TICKERS, key=lambda t: float(trailing[t]))

        target = dict(flat)
        for ticker in ranked[:N_SIDE]:
            target[ticker] = LEG_WEIGHT
        for ticker in ranked[-N_SIDE:]:
            target[ticker] = -LEG_WEIGHT
        return target

"""Weekday long-short in euro country ETFs (Monday long, Friday short).

Paper: Rossi, M. and Gunardi, A. (2018), "Efficient Market Hypothesis And Stock
Market Anomalies: Empirical Evidence In Four European Countries", Journal of
Applied Business Research 34(1). doi:10.19030/jabr.v34i1.10111

Rules (meta.json "rules"):
1. Universe: EWQ, EWG, EWI, EWP, treated as one equal-weight basket (each ETF
   gets 25% of the basket weight).
2. Rebalance daily. On each decision day, use the weekday of the session close
   on which the decision is made.
3. If the decision day is a Monday: set the target weight to +0.25 in each of
   the four ETFs (long basket, gross 1.0).
4. If the decision day is a Friday: set the target weight to -0.25 in each of
   the four ETFs (short basket, gross 1.0).
5. On Tuesday, Wednesday and Thursday decision days: set all weights to 0
   (flat). Each position therefore lasts one session before the next day's
   decision replaces it.
6. If a Monday or Friday is a market holiday, no trade is made for that week's
   signal on that day (the position stays flat).
7. No leverage beyond gross 1.0. Cash earns nothing.

Implementation notes
* The weekday is that of ctx.date, the decision session. A holiday Monday or
  Friday is not a session, so the engine never calls ``weights`` on it and no
  signal is generated (rule 6 holds automatically); the substitute session gets
  the signal of its own weekday.
* Tuesday-Thursday return explicit zeros (flat), not ``None``.
* Execution happens at the next session's close (engine lag), as noted in the
  meta deviations.
* The signal needs no price history, so lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["EWQ", "EWG", "EWI", "EWP"]
LEG_WEIGHT = 0.25
MONDAY = 0
FRIDAY = 4


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = int(pd.Timestamp(ctx.date).day_of_week)
        if weekday == MONDAY:
            w = LEG_WEIGHT
        elif weekday == FRIDAY:
            w = -LEG_WEIGHT
        else:
            w = 0.0
        return {t: float(w) for t in self.universe}

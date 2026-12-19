"""Sell in May into a minimum-volatility ETF (SPY in winter, USMV in summer).

Paper: Fiore, C. and Saha, A. (2015), "A Tale of Two Anomalies: Higher Returns
of Low-Risk Stocks and Return Seasonality", Financial Review.
doi:10.1111/fire.12066

Rules (meta.json "rules"):
1. Universe: SPY and USMV only. Decide on the last NYSE session of each month,
   using only the calendar month of that date.
2. If the decision month is November, December, January, February, March or
   April, the target is 100% SPY and 0% USMV (so the position is SPY from the
   November month-end through the April month-end signal).
3. If the decision month is May, June, July, August, September or October, the
   target is 100% USMV and 0% SPY.
4. Concretely: at the April month-end close the strategy decides to hold USMV
   for May-October, and at the October month-end close it switches back to SPY.
   Trades execute at the next session's close under the engine's standard
   timing.
5. No leverage, no shorts, no cash. The strategy is always fully invested, so
   it is never out of the equity market.

Implementation notes
* The signal is only the calendar month of ctx.date; prices are not used.
* Rules 2-4 conflict on the decision months themselves: rule 2 lists April as
  an SPY month while rule 4 says the April month-end switches to USMV (and
  likewise October). We follow rule 4 and its parenthetical in rule 2: the
  April month-end decision targets USMV and the October month-end decision
  targets SPY. So the target depends on the month that follows the decision
  month: USMV when that month is May-October, SPY when it is November-April.
  Decisions made at month-ends from April to September therefore target USMV,
  and decisions from October to March target SPY.
* The engine's forced first decision (two sessions before 2018-01-01, in
  December 2017) is not a month-end; it uses the same calendar-month rule, so
  it targets SPY.
* Both ETFs get an explicit weight (1.0 or 0.0) at every decision, so the
  portfolio is reset to exactly 100% in one ETF each month-end.
* lookback is minimal because no price history is needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RISK_ON = "SPY"
LOW_RISK = "USMV"
# Decision months whose following month falls in May-October.
LOW_RISK_DECISION_MONTHS = {4, 5, 6, 7, 8, 9}


class Strategy(BaseStrategy):
    universe = ["SPY", "USMV"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.month in LOW_RISK_DECISION_MONTHS:
            return {RISK_ON: 0.0, LOW_RISK: 1.0}
        return {RISK_ON: 1.0, LOW_RISK: 0.0}

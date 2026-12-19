"""January effect in ASEAN country ETFs.

Paper: Mubaroq, A. C., Setyorini, C. T., Rafinda, A., Ramdhani, P. F.,
Alhendi, O. and Ikhsanudin, M. A. (2025), "Market Anomalies and Investor
Behavior: The January Effect in ASEAN Countries", ETIKONOMI 24(2), 407-424.
doi:10.15408/etk.v24i2.41491

Rules (meta.json "rules"):
1. Universe: equal-weight basket of EWM, EIDO, EPHE, THD, EWS and VNM (each 1/6
   of NAV when invested).
2. Rebalance monthly, on the last session of each month, using the calendar
   month of the decision date.
3. If the decision date falls in December (the last session of December), set
   target weight 1/6 for each of the six ETFs; they are held through January.
   Trades fill at the next session's close.
4. At every other month-end, including the last session of January, set all
   weights to 0 (cash, no interest).
5. If an ETF has no price on a decision date, split the weight equally among
   the ETFs that do have prices.
6. The strategy is expected to be invested about 1 month in 12 and out of the
   market the rest of the year.

Implementation notes
* The decision is taken from the calendar month of ctx.date alone: December ->
  invested, any other month -> cash. The engine's one forced initial decision
  (two sessions before 2018-01-01) falls in late December 2017, so it also
  invests; the true December month-end decision a few sessions later gives the
  same target, as rule 3 intends.
* "No price" means a missing (NaN) or non-positive close on the decision date;
  the invested weight (100% of NAV) is split equally among the ETFs priced that
  day. If none is priced, the portfolio stays in cash.
* lookback = 5: only the decision date's close is needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

INVEST_MONTH = 12  # December month-end -> hold through January
TICKERS = ["EWM", "EIDO", "EPHE", "THD", "EWS", "VNM"]


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.date.month != INVEST_MONTH:
            return {t: 0.0 for t in self.universe}
        last = prices.iloc[-1]
        priced = []
        for t in self.universe:
            if t in last.index:
                p = float(last[t])
                if math.isfinite(p) and p > 0.0:
                    priced.append(t)
        if not priced:
            return {t: 0.0 for t in self.universe}
        w = 1.0 / len(priced)
        return {t: (w if t in priced else 0.0) for t in self.universe}

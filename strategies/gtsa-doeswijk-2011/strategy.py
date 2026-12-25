"""Long-short global sector allocation with momentum and sell-in-May.

Paper: Doeswijk, R. Q. and van Vliet, P. (2011), "Global Tactical Sector
Allocation: A Quantitative Approach", The Journal of Portfolio Management
38(1). doi:10.3905/jpm.2011.38.1.029

Rules (meta.json "rules"):
1. Universe: IXC, MXI, EXI, RXI, KXI, IXJ, IXG, IXN, IXP, JXI. Decisions are
   made at the last session of each month using adjusted closes. A month-end
   price is the close on the last session of a calendar month, and the decision
   date's close counts as the latest month-end.
2. Signal A (1-month momentum): for each ETF, the return from the previous
   month-end close to the current month-end close. Rank the ten ETFs; sleeve A
   is long the top 3 at +1/3 each and short the bottom 3 at -1/3 each, with zero
   in the other 4.
3. Signal B (12-1 month momentum): for each ETF, the return from the month-end
   close 12 months before the decision date to the month-end close 1 month
   before it (the latest month is skipped). Rank the ten ETFs; sleeve B is long
   the top 3 at +1/3 each and short the bottom 3 at -1/3 each, with zero in the
   other 4.
4. Signal C (sell-in-May seasonal): look at the calendar month that is about to
   start (the month after the decision month). Cyclical sectors are MXI, EXI,
   RXI, IXG and IXN; defensive sectors are KXI, IXJ, IXP and JXI; IXC is neutral
   and gets zero.
5. If the coming month is November, December, January, February, March or April,
   sleeve C is +1/5 in each cyclical ETF and -1/4 in each defensive ETF. If it
   is May to October, sleeve C is -1/5 in each cyclical ETF and +1/4 in each
   defensive ETF.
6. The target weight of each ETF is the simple average of its weights in sleeves
   A, B and C (one third each). Do not rescale after netting, so gross exposure
   is at most 2 and net exposure is zero.
7. Trade to these target weights every month. Until every ETF has the 13
   month-end closes that signal B needs, hold no position.

Implementation notes
* Month-end closes are the last close of each calendar month in the window, so
  the decision date's close is the latest one. (This also applies to the
  engine's forced initial decision, which is not a month-end.)
* Ranking ties are broken by the order of the tickers in ``universe``: the
  earlier ticker ranks higher.
* lookback = 300 sessions (about 14 months) always contains 13 month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTH_ENDS_NEEDED = 13
N_LEGS = 3
CYCLICAL = ["MXI", "EXI", "RXI", "IXG", "IXN"]
DEFENSIVE = ["KXI", "IXJ", "IXP", "JXI"]
WINTER_MONTHS = (11, 12, 1, 2, 3, 4)


class Strategy(BaseStrategy):
    universe = ["IXC", "MXI", "EXI", "RXI", "KXI", "IXJ", "IXG", "IXN", "IXP", "JXI"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[self.universe]
        month_end = closes.groupby(closes.index.to_period("M")).last()
        recent = month_end.iloc[-MONTH_ENDS_NEEDED:]
        if len(recent) < MONTH_ENDS_NEEDED or bool(recent.isna().any().any()):
            return {t: 0.0 for t in self.universe}

        sleeve_a = self._momentum_sleeve(recent.iloc[-1] / recent.iloc[-2] - 1.0)
        sleeve_b = self._momentum_sleeve(recent.iloc[-2] / recent.iloc[0] - 1.0)
        sleeve_c = self._seasonal_sleeve(ctx.date.month % 12 + 1)

        return {t: (sleeve_a[t] + sleeve_b[t] + sleeve_c[t]) / 3.0 for t in self.universe}

    def _momentum_sleeve(self, signal: pd.Series) -> dict[str, float]:
        ranked = list(signal.sort_values(ascending=False, kind="stable").index)
        sleeve = {t: 0.0 for t in self.universe}
        for ticker in ranked[:N_LEGS]:
            sleeve[ticker] = 1.0 / N_LEGS
        for ticker in ranked[-N_LEGS:]:
            sleeve[ticker] = -1.0 / N_LEGS
        return sleeve

    def _seasonal_sleeve(self, coming_month: int) -> dict[str, float]:
        sign = 1.0 if coming_month in WINTER_MONTHS else -1.0
        sleeve = {t: 0.0 for t in self.universe}
        for ticker in CYCLICAL:
            sleeve[ticker] = sign / len(CYCLICAL)
        for ticker in DEFENSIVE:
            sleeve[ticker] = -sign / len(DEFENSIVE)
        return sleeve

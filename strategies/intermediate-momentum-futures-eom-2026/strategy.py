"""Intermediate-horizon momentum on futures.

Paper: Eom, C. (2026), "Cross-Sectional Momentum and Idiosyncratic Momentum:
Different Portfolios, Same Phenomenon", Korean Journal of Financial Studies
55(6), 559-634. doi:10.2139/ssrn.7766358

Rules (meta.json "rules"):
1. The universe is sixteen front-month futures: ES, NQ, ZN, ZB, CL, NG, GC, HG,
   ZC, ZS, ZW, LE, 6E, 6J, 6B and 6A (our choice; the paper sorts Korean stocks).
2. On the last session of each month, compute each market's total return over
   months t-12 to t-7, where t is the coming holding month: compound the daily
   returns from the close of the month-end twelve months before the decision
   date to the close of the month-end six months before it. The six most recent
   months are not used. A market without the full window of prices is left out
   of that month's ranking.
3. Rank the available markets on this return and form ten-group extremes: the
   winners are the top tenth and the losers the bottom tenth, with the number in
   each equal to the number of ranked markets divided by 10, rounded to the
   nearest whole number and at least 1, which is 2 of 16 (the rounding is our
   choice).
4. Buy the winners in equal weights totalling +100% of NAV and short the losers
   in equal weights totalling -100% of NAV (with 2 per side: +50% each long and
   -50% each short). All other markets have zero weight.
5. Hold the positions for one month, then re-rank and reset the weights at the
   next month-end. Portfolios do not overlap, and there are no stops, volatility
   scaling or other filters.

Implementation notes
* Month-end closes are the last available close of each calendar month in the
  window. With m0 the decision month and mk the month k months earlier, the
  signal is close[m6] / close[m12] - 1, which equals the compounded daily returns
  on the back-adjusted series.
* A market is ranked only if it has a positive price at m12 and at m6 and a
  price on the decision date.
* Half-way counts round up. Ties in the signal are broken by universe order
  (the earlier ticker ranks higher).
* If fewer than 2 markets can be ranked, nothing is held.
* The engine's one forced initial decision is not a month-end; there the current
  calendar month is treated as m0.
* lookback = 300 sessions (about 14 months) always contains the 13 month-ends
  needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

START_MONTHS_BACK = 12
END_MONTHS_BACK = 6
GROUPS = 10
LEG_GROSS = 1.0
MIN_RANKED = 2


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F", "LE=F", "6E=F", "6J=F", "6B=F", "6A=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) <= START_MONTHS_BACK:
            return {}

        start = month_end.iloc[-(START_MONTHS_BACK + 1)]
        end = month_end.iloc[-(END_MONTHS_BACK + 1)]
        current = prices.iloc[-1]

        signals: dict[str, float] = {}
        for ticker in self.universe:
            if pd.isna(current[ticker]) or pd.isna(start[ticker]) or pd.isna(end[ticker]):
                continue
            if start[ticker] <= 0.0 or end[ticker] <= 0.0:
                continue
            signals[ticker] = float(end[ticker] / start[ticker] - 1.0)

        if len(signals) < MIN_RANKED:
            return {}

        # sorted() is stable, so equal signals keep the universe order.
        ranked = sorted(signals, key=lambda t: -signals[t])
        n_side = max(1, int(len(ranked) / GROUPS + 0.5))
        side_weight = LEG_GROSS / n_side

        target = {ticker: side_weight for ticker in ranked[:n_side]}
        target.update({ticker: -side_weight for ticker in ranked[-n_side:]})
        return target

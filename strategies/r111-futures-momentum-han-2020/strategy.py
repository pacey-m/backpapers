"""Cross-asset futures momentum (11-month return, skipping the latest month).

Paper: Han, M., Lee, D.-H. and Kang, H.-G. (2020), "Market anomalies in the
Korean stock market", Journal of Derivatives and Quantitative Studies 28(2),
3-50. doi:10.1108/jdqs-03-2020-0004

Rules (meta.json "rules"):
1. The universe is 30 CME futures (front contract, returns free of roll jumps):
   ES, NQ, YM, ZT, ZF, ZN, ZB, CL, NG, RB, HO, GC, SI, HG, PL, ZC, ZS, ZW, KE,
   ZM, ZL, LE, HE, GF, 6E, 6J, 6B, 6A, 6C, 6S (our choice of markets).
2. Decide once a month, at the close of the last session of each month; the new
   positions replace the old ones.
3. For each market, take the last close of every calendar month. With month m
   the month that is just ending, the signal is the cumulative return over the
   11 months that skip the latest one: close at end of month m-1 divided by
   close at end of month m-12, minus 1.
4. Rank all markets that have a valid signal from lowest to highest and form
   deciles: each extreme group holds n = floor(N/10 + 0.5) markets, at least 1,
   where N is the number of ranked markets (n = 3 when all 30 are available)
   (rounding is our choice).
5. Go long the n markets with the highest signal (High decile) and short the n
   markets with the lowest signal (Low decile). All other markets have zero
   weight.
6. Weight equally within each side (our choice, in place of value weighting):
   +1/n per long market and -1/n per short market, so the long side is 100% and
   the short side 100% of NAV in notional terms.
7. Hold for one month, until the next month-end decision. There are no stops,
   trend filters or volatility scaling.

Implementation notes
* Month m is the calendar month of the decision date. Months m-1 and m-12 are
  looked up by calendar month, and each month-end close is the last available
  close in that month.
* A market is ranked only if it has a price on the decision date and positive
  closes at both month-ends. With fewer than 2 ranked markets, nothing is held.
* Ties are broken by the order of the universe list (stable sort).
* The engine's one forced initial decision, shortly before OOS_START, is not a
  month-end; the month it falls in is treated as month m.
* lookback = 300 sessions always reaches back to the end of month m-12.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP_MONTHS = 1
FORMATION_END_MONTHS = 12
DECILES = 10
MIN_RANKED = 2


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F",
        "CL=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices.reindex(columns=self.universe)
        month_end = closes.groupby(closes.index.to_period("M")).last()

        month = ctx.date.to_period("M")
        ends = month_end.reindex([month - FORMATION_END_MONTHS, month - SKIP_MONTHS])
        start = ends.iloc[0]
        end = ends.iloc[1]

        valid = (start > 0.0) & (end > 0.0) & closes.iloc[-1].notna()
        signal = (end[valid] / start[valid] - 1.0).dropna()

        target = {ticker: 0.0 for ticker in self.universe}
        count = len(signal)
        if count < MIN_RANKED:
            return target

        n = max(1, math.floor(count / DECILES + 0.5))
        ranked = signal.sort_values(kind="stable")
        for ticker in ranked.index[-n:]:
            target[ticker] = 1.0 / n
        for ticker in ranked.index[:n]:
            target[ticker] = -1.0 / n
        return target

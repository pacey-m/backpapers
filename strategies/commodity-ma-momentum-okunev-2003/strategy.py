"""Moving-average momentum across commodity futures.

Paper: Okunev, J. and White, D. R. (2003), "Do Momentum-Based Strategies Still
Work in Foreign Currency Markets?", Journal of Financial and Quantitative
Analysis 38(2), 425-447. doi:10.2307/4126758
(The paper studies currencies; meta.json transfers its rule to commodities.)

Rules (meta.json "rules"):
1. The universe is the 12 commodity futures CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F,
   ZS=F, ZW=F, LE=F, HE=F, KT=F and YO=F, using the front-contract
   back-adjusted price series.
2. Decide on the last session of each month. For each market, take the
   month-end closes (the last available close of each calendar month) for the
   current month and the 11 months before it.
3. A market is eligible only if all 12 month-end closes exist and are positive.
4. For each eligible market, the signal is the current month-end close divided
   by the simple average of the 12 month-end closes (including the current
   one), minus 1.
5. Rank the eligible markets by the signal. Go long the 3 with the highest
   signal and short the 3 with the lowest, regardless of the sign of the signal.
6. Each long position has a weight of +1/6 of NAV and each short position -1/6,
   giving 50% long, 50% short and gross exposure of 100%. All other markets have
   a weight of 0.
7. If fewer than 6 markets are eligible, hold no positions.
8. Hold the positions until the next month-end, when the ranking is repeated.

Implementation notes
* Month-end closes are the last non-missing close of each calendar month in the
  window. A market with no price in one of the 12 months, including the current
  one, is not eligible.
* The engine's one forced initial decision is usually not a month-end; there the
  latest close of the month stands in for the current month-end close.
* Ties in the signal are broken by the order of the instrument list.
* lookback = 270 sessions always reaches back over the 11 earlier month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS = 12
N_SIDE = 3
POSITION = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "NG=F", "GC=F", "SI=F", "HG=F", "ZC=F",
        "ZS=F", "ZW=F", "LE=F", "HE=F", "KT=F", "YO=F",
    ]
    rebalance = "M"
    lookback = 270

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < MONTHS:
            return target
        window = month_end.iloc[-MONTHS:]

        # NaN > 0 is False, so this also requires all 12 closes to exist.
        valid = (window > 0).all()
        eligible = [t for t in self.universe if t in window.columns and bool(valid[t])]
        if len(eligible) < 2 * N_SIDE:
            return target

        closes = window[eligible]
        signal = closes.iloc[-1] / closes.mean() - 1.0

        # sorted() is stable, so ties keep the order of the instrument list.
        ranked = sorted(eligible, key=lambda t: -float(signal[t]))
        for ticker in ranked[:N_SIDE]:
            target[ticker] = POSITION
        for ticker in ranked[-N_SIDE:]:
            target[ticker] = -POSITION
        return target

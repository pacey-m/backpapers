"""Cross-asset futures momentum (long-short).

Paper: Battistella, A., Bertrand, J.-C., Coqueret, G. and McLoughlin, N. (2026),
"Inside Schrödinger's Box: The Multiverse of Multi-Asset Backtesting",
The Journal of Portfolio Management. doi:10.3905/jpm.2026.106

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F,
   LE=F and HE=F (front contracts, back-adjusted prices).
2. Rebalance on the last session of each month. Take each market's month-end
   closes, using the last available close in each calendar month.
3. Signal: the 12-month return, equal to the current month-end close divided by
   the month-end close 12 months earlier, minus 1. No most-recent month is
   skipped.
4. A market is eligible only if it has both of these closes. If fewer than 9
   markets are eligible, hold no positions.
5. Rank the eligible markets by the signal. Let k be the number of eligible
   markets divided by 3, rounded to the nearest whole number (4 when all 13 are
   eligible).
6. Go long the k markets with the highest signal, each with a weight of +0.50/k
   of NAV (+12.5% each when k is 4).
7. Go short the k markets with the lowest signal, each with a weight of -0.50/k
   of NAV (-12.5% each when k is 4).
8. All other markets get zero weight. Gross notional exposure is 100% of NAV
   (50% long, 50% short), with no volatility scaling.
9. Ties in the signal are broken by the order of the universe list above.

Implementation notes
* "12 months earlier" is the calendar month 12 months before the decision date's
  month, not a count of rows.
* A close that is missing or not positive makes the market ineligible.
* There is one ranking, from highest to lowest signal, with tied markets kept in
  universe order. Longs are its first k names and shorts its last k, so the two
  legs never overlap.
* The engine's forced initial decision is not a month-end; there the latest
  close stands in for the current month-end close.
* lookback = 300 sessions (about 14 months) always reaches the month-end 12
  months earlier.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_MONTHS = 12
MIN_ELIGIBLE = 9
LEG_EXPOSURE = 0.50


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F",
        "HG=F", "ZC=F", "ZS=F", "ZW=F", "LE=F", "HE=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        current = prices.index[-1].to_period("M")
        closes = month_end.reindex([current - MOMENTUM_MONTHS, current])
        past = closes.iloc[0]
        latest = closes.iloc[1]

        # Built in universe order; comparisons with NaN are False.
        signal: dict[str, float] = {}
        for ticker in self.universe:
            if ticker in closes.columns and past[ticker] > 0 and latest[ticker] > 0:
                signal[ticker] = float(latest[ticker] / past[ticker] - 1.0)

        target = {ticker: 0.0 for ticker in self.universe}
        if len(signal) < MIN_ELIGIBLE:
            return target

        # sorted() is stable, so ties stay in universe order.
        ranked = sorted(signal, key=lambda ticker: -signal[ticker])
        k = int(round(len(ranked) / 3))
        for ticker in ranked[:k]:
            target[ticker] = LEG_EXPOSURE / k
        for ticker in ranked[-k:]:
            target[ticker] = -LEG_EXPOSURE / k
        return target

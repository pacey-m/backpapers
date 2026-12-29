"""Five-ETF dual-momentum rotation (top two, 6-9 months).

Paper: Elangovan, S. (2026), "Predictable but Not Tradeable: A Pre-Registered
Test of Retail Trading Strategies on US Stocks, Futures and Options, 2016-2026",
Zenodo. doi:10.5281/zenodo.25451118

Rules (meta.json "rules"):
1. The ranked universe is SPY, QQQ, GLD, IEF and DBC; BIL is the T-bill holding
   and is never ranked. Decide once a month, at the close of the last session of
   the month.
2. For each of the five ETFs and for BIL, compute a momentum score from
   month-end adjusted closes: the simple average of the total returns over the
   last 6, 7, 8 and 9 months, each being the current month-end close divided by
   the close k month-ends earlier, minus 1, with no skipped month (the averaging
   of the four horizons is our choice).
3. Select the two of the five ETFs with the highest scores and give each a slot
   of 50% of NAV.
4. For each slot separately, hold the selected ETF only if its score is strictly
   greater than BIL's score (comparing on the same score is our choice);
   otherwise put that 50% into BIL. If both slots fail, hold 100% BIL. The
   portfolio is long only and unleveraged, and weights are reset to these targets
   at every month-end.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  decision date's close is the current month-end close. (The engine's one forced
  initial decision is not a month-end; there the latest close stands in for it.)
* At least 10 month-end closes are needed for every ETF and BIL; until then all
  weights are zero.
* Ties in score are broken by the order SPY, QQQ, GLD, IEF, DBC.
* lookback = 260 sessions (about 12 months) always contains at least 10
  month-ends.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RANKED = ["SPY", "QQQ", "GLD", "IEF", "DBC"]
TBILL = "BIL"
HORIZONS = (6, 7, 8, 9)
MIN_MONTH_ENDS = max(HORIZONS) + 1
TOP_N = 2
SLOT = 0.50


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "GLD", "IEF", "DBC", "BIL"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < MIN_MONTH_ENDS:
            return target
        recent = month_end.iloc[-MIN_MONTH_ENDS:]
        if recent[self.universe].isna().any().any():
            return target

        current = recent.iloc[-1]
        score = sum(current / recent.iloc[-1 - k] - 1.0 for k in HORIZONS) / len(HORIZONS)

        # sorted() is stable, so tied scores keep the order of RANKED.
        selected = sorted(RANKED, key=lambda t: -float(score[t]))[:TOP_N]
        for ticker in selected:
            if score[ticker] > score[TBILL]:
                target[ticker] += SLOT
            else:
                target[TBILL] += SLOT
        return target

"""Cross-asset futures momentum spread (12-1 winners minus losers).

Paper: Husodo, Z. A. and Awwaliyah, I. N. (2019), "The Extended Fama-French Three
Factor Model : Revisited", Indonesian Capital Market Review 10(2).
doi:10.21002/icmr.v10i2.11181

Rules (meta.json "rules"):
1. Trade on the last session of each month. The universe is the 14 futures ES=F,
   NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F and
   6A=F (front contract, back-adjusted prices).
2. For each market, take the last available close of each calendar month, counting
   the decision date's close as the current month-end t.
3. Signal = (close at month-end t-1) / (close at month-end t-12) - 1. This is the
   11-month return that covers the past year and skips the most recent month.
4. A market is eligible only if it has both of those month-end closes and a current
   price. Let N be the number of eligible markets and K = floor(0.3 * N + 0.5),
   which is 4 when all 14 are eligible.
5. Rank the eligible markets by the signal from highest to lowest, breaking ties
   by the order of the universe list.
6. Go long the top K markets and short the bottom K markets, in equal notional
   weights of 1/K each, so the long side is +100% of NAV and the short side is
   -100% (with K = 4, +25% or -25% per market).
7. All other markets get zero weight. If fewer than 7 markets are eligible, hold
   no positions.
8. Weights are reset to these targets at every month-end. There is no volatility
   scaling.

Implementation notes
* "A current price" is read as a non-missing close on the decision date itself.
* The engine's one forced initial decision before OOS_START is not a month-end;
  there the latest close stands in for the current month-end.
* lookback = 300 sessions (about 14 months) always contains the 13 month-end rows
  (t-12 to t) that the signal needs.
* Gross exposure is 2 (K is 2, 3 or 4, so it does not round above 2).
* Futures contracts are large, so a small account cannot hold the exact weights.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
SKIP_MONTHS = 1
SIDE_FRACTION = 0.3
MIN_ELIGIBLE = 7


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F",
        "HG=F", "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F", "6A=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}

        history = prices[self.universe]
        month_end = history.groupby(history.index.to_period("M")).last()
        if len(month_end) <= FORMATION_MONTHS:
            return target

        recent = month_end.iloc[-1 - SKIP_MONTHS]
        base = month_end.iloc[-1 - FORMATION_MONTHS]
        signal = (recent / base - 1.0).replace([np.inf, -np.inf], np.nan)

        # The Series stays in universe order, so a stable sort breaks ties by it.
        eligible = signal[signal.notna() & history.iloc[-1].notna()]
        count = len(eligible)
        if count < MIN_ELIGIBLE:
            return target

        side = math.floor(SIDE_FRACTION * count + 0.5)
        ranked = eligible.sort_values(ascending=False, kind="stable")
        for ticker in ranked.index[:side]:
            target[ticker] = 1.0 / side
        for ticker in ranked.index[-side:]:
            target[ticker] = -1.0 / side
        return target

"""Daily moving average timing on Brent crude oil futures (MA40 to MA200).

Paper: Chang, C.-L., Ilomäki, J., Laurila, H. and McAleer, M. J. (2018), "Moving
Average Market Timing in European Energy Markets: Production Versus Emissions",
Energies 11(12), 3281. doi:10.3390/en11123281

Rules (meta.json "rules"):
1. Trade one market, Brent crude oil futures (BZ=F, front contract). Decide after
   the close of every session.
2. Compute nine simple moving averages of daily closes of the back-adjusted
   futures series, over 200, 180, 160, 140, 120, 100, 80, 60 and 40 sessions.
   Each average includes the decision date's close.
3. Each of the nine windows is a separate rule: it is long if the decision date's
   close is strictly above its average, and otherwise it is in cash. No short
   positions. Trades execute at the next session's close.
4. The target weight of BZ=F, as notional exposure, is the number of long rules
   divided by 9, that is, the equal-weight average of the nine rules (combining
   them into one position is our choice). The remainder is cash, so the strategy
   is expected to be partly or fully out of the market a substantial part of the
   time.

Implementation notes
* The target weight k/9 is returned on every session.
* The weight is 0 until 200 closes are available.
* A close equal to its average counts as not long.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BZ=F"
WINDOWS = (200, 180, 160, 140, 120, 100, 80, 60, 40)


class Strategy(BaseStrategy):
    universe = ["BZ=F"]
    rebalance = "D"
    lookback = 200

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices[TICKER].dropna()
        if len(closes) < max(WINDOWS):
            return {TICKER: 0.0}
        last = float(closes.iloc[-1])
        n_long = sum(1 for n in WINDOWS if last > float(closes.iloc[-n:].mean()))
        return {TICKER: n_long / len(WINDOWS)}

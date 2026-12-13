"""Equal-weighted basket of Bitcoin miners pivoting to AI/HPC.

Paper: Krause, D. (2026), "From Bitcoin Mining to AI Infrastructure: Historical
Equity Returns and Risk-adjusted Performance, 2022-2026", SSRN.
doi:10.2139/ssrn.7704941

Rules (meta.json "rules"):
1. The universe is IREN, CIFR, WULF and APLD.
2. Decisions are made only on the last trading session of March, June,
   September and December.
3. On the first decision date of the backtest, also set the weights
   immediately, even if that month is not a quarter-end.
4. On each quarter-end decision date, set each of the four stocks to a weight
   of 25% of NAV. Do not use any signal, filter or cash position.
5. On all other month-ends, return no change, so weights drift with prices
   until the next quarter-end.

Implementation notes
* rebalance = "M": the engine calls weights on each month-end (plus one forced
  initial decision that is usually not a month-end). Quarter-ends are month-ends
  whose month is 3, 6, 9 or 12.
* The strategy keeps no state, so "the first decision date" is detected as
  "nothing is held yet" (ctx.holdings is empty). After the first decision the
  basket is always fully invested, so holdings are empty only on that first call.
* If a ticker has no price on a decision date (the engine should not pass one),
  its 25% is split equally among the tickers that do have a price, as the
  extraction step specified.
* No signal needs history; lookback is kept small so the start of the backtest
  is limited only by the youngest listing (APLD, April 2022).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

QUARTER_END_MONTHS = (3, 6, 9, 12)


class Strategy(BaseStrategy):
    universe = ["IREN", "CIFR", "WULF", "APLD"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        first_decision = len(ctx.holdings) == 0
        if not first_decision and ctx.date.month not in QUARTER_END_MONTHS:
            return None

        last = prices.iloc[-1]
        priced = [
            t for t in self.universe
            if t in last.index and not math.isnan(float(last[t])) and float(last[t]) > 0.0
        ]
        if not priced:
            return None
        w = 1.0 / len(priced)
        return {t: (w if t in priced else 0.0) for t in self.universe}

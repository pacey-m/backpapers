"""January effect in bond, commodity and currency futures.

Paper: Eduah, N., Debrah, G., Aidoo, E. K. and Mettle, F. O. (2024), "Comparative
analysis of stochastic seasonality, January effect and market efficiency between
emerging and industrialized markets", Heliyon 10(7), e28301.
doi:10.1016/j.heliyon.2024.e28301

Rules (meta.json "rules"):
1. Trade fifteen front-contract futures: ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F,
   ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F, 6B=F and 6A=F (our choice of
   non-equity markets).
2. The only signal is the calendar month: January is treated as the high-return
   month and all other months as not (the paper's January dummy). No price-based
   signal or filter is used.
3. At the month-end decision on the last session of December, set each future to
   a long weight of +1/15 of NAV (long in January only is our trading translation
   of the test; equal weights and no volatility scaling are our choice).
4. At the month-end decision on the last session of every other month, including
   January, set all weights to zero, so the portfolio is out of the market about
   eleven months of the year. Trades fill at the next session's close.

Implementation notes
* The long position is set only when the decision date is the last session of
  December. The engine's forced initial decision (two sessions before
  OOS_START) is not a month-end, so it returns zero weights. The regular
  December month-end decision that follows opens the position.
* A market with no price on the decision date gets weight 0. Its 1/15 share is
  not redistributed to the others.
* The position runs from the first January close to the first February close,
  because trades fill one session after the decision.
* No price history is needed, so lookback is 1.
* Futures contracts are large, so a small account cannot hold these weights
  exactly.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_MONTH = 12  # decide at the end of December to be long in January
SLICE = 1.0 / 15.0


class Strategy(BaseStrategy):
    universe = [
        "ZN=F", "ZB=F",
        "CL=F", "NG=F",
        "GC=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F",
        "LE=F", "HE=F",
        "6E=F", "6J=F", "6B=F", "6A=F",
    ]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if not (ctx.is_month_end and ctx.date.month == SIGNAL_MONTH):
            return {t: 0.0 for t in self.universe}
        close = prices.iloc[-1]
        return {t: (SLICE if pd.notna(close[t]) else 0.0) for t in self.universe}

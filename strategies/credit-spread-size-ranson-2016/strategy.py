"""Credit-spread signal for small versus large caps.

Paper: Ranson, R. D. (2016), "Some Empirical Foundations for Tactical Asset
Allocation", The Journal of Wealth Management 19(3), 62.
doi:10.3905/jwm.2016.19.3.062

Rules (meta.json "rules"):
1. On the last trading session of each month, take the adjusted close of HYG and
   of IEI on that date and on the last trading session of the month 12 months
   earlier.
2. Compute each fund's 12-month total return as the latest month-end close
   divided by the month-end close 12 months earlier, minus 1.
3. If HYG's 12-month return is strictly greater than IEI's (credit spreads read
   as narrowing), set IWM to +50% of NAV and SPY to -50% of NAV.
4. Otherwise (spreads read as widening or unchanged), set SPY to +50% of NAV and
   IWM to -50% of NAV.
5. HYG and IEI are never traded (weight 0). The rest of the capital stays in
   uninvested cash.
6. Hold the positions until the next month-end, when the signal is re-evaluated
   and both legs are reset to their target weights.
7. If 12 months of month-end history is not available for HYG or IEI, hold no
   positions.

Implementation notes
* A month-end close is the row of the last session of each calendar month in the
  window. The latest month-end and the one 12 months before it span 13
  month-end observations.
* The engine's forced initial decision is not a month-end. There the signal of
  the last completed month-end is used (the current, unfinished month is
  dropped), which is the position rule 6 would be holding on that date.
* If any of the four required HYG/IEI closes is missing, all weights are zero.
* lookback = 300 sessions covers 13 month-ends, also at the initial decision.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_MONTHS = 12
LEG = 0.50
SIGNAL_TICKERS = ["HYG", "IEI"]


class Strategy(BaseStrategy):
    universe = ["HYG", "IEI", "IWM", "SPY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        months = prices.index.to_period("M")
        month_end = prices.loc[~months.duplicated(keep="last"), SIGNAL_TICKERS]
        if not ctx.is_month_end:
            month_end = month_end.iloc[:-1]
        if len(month_end) < LOOKBACK_MONTHS + 1:
            return flat

        latest = month_end.iloc[-1]
        earlier = month_end.iloc[-(LOOKBACK_MONTHS + 1)]
        returns = latest / earlier - 1.0
        if returns.isna().any():
            return flat

        side = LEG if float(returns["HYG"]) > float(returns["IEI"]) else -LEG
        return {"HYG": 0.0, "IEI": 0.0, "IWM": side, "SPY": -side}

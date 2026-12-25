"""Inflation-regime dynamic asset allocation.

Paper: Kumar, K. (2023), "Dynamic Asset Allocation in an Inflationary Macro
Regime", International Journal of Technology Management and Humanities.
https://ijtmh.com/index.php/ijtmh/article/view/166

Rules (meta.json "rules"):
1. Decide at the last session of each month, using adjusted daily closes.
   Month-end prices are the last close of each calendar month, and the current
   decision date is the latest month-end.
2. Breakeven signal: compute the 6-month return (latest month-end close divided
   by the month-end close 6 months earlier, minus 1) of TIP and of IEF. The
   signal is +1 if TIP's return is strictly greater than IEF's, otherwise -1.
3. Commodity signal: compute the 6-month return of DBC in the same way. The
   signal is +1 if it is strictly greater than 0, otherwise -1.
4. Regime: inflationary if both signals are +1, disinflationary if both are -1,
   mixed otherwise.
5. Inflationary regime: long DBC, GLD and XLE at one third of NAV each (100%
   long in total); short TLT and XLK at 50% of NAV each (100% short in total).
6. Disinflationary regime: the exact opposite, short DBC, GLD and XLE at one
   third of NAV each and long TLT and XLK at 50% of NAV each.
7. Mixed regime: all weights are zero (cash).
8. TIP and IEF are used only for the signal and always have weight 0. Weights
   are reset to these targets at every month-end.

Implementation notes
* "One third of NAV" is coded as 0.3333, so that floating-point rounding cannot
  push gross exposure above the engine's limit of 2.
* All weights are zero until there are 7 month-end closes for TIP, IEF and DBC,
  or if the latest price of any traded ticker is missing.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the current month-end close.
* lookback = 160 sessions always contains at least 7 calendar months.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_MONTHS = 6
SIGNAL_TICKERS = ["TIP", "IEF", "DBC"]
REAL_ASSETS = ["DBC", "GLD", "XLE"]
DURATION_ASSETS = ["TLT", "XLK"]
REAL_WEIGHT = 0.3333
DURATION_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["DBC", "GLD", "XLE", "TLT", "XLK", "TIP", "IEF"]
    rebalance = "M"
    lookback = 160

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {t: 0.0 for t in self.universe}

        month_end = prices.groupby(prices.index.to_period("M")).last()
        signal = month_end[SIGNAL_TICKERS]
        if len(signal) < RETURN_MONTHS + 1:
            return cash
        latest = signal.iloc[-1]
        earlier = signal.iloc[-(RETURN_MONTHS + 1)]
        returns = latest / earlier - 1.0
        if returns.isna().any():
            return cash
        if prices[REAL_ASSETS + DURATION_ASSETS].iloc[-1].isna().any():
            return cash

        breakeven = 1 if returns["TIP"] > returns["IEF"] else -1
        commodity = 1 if returns["DBC"] > 0.0 else -1
        if breakeven != commodity:
            return cash

        # +1 = inflationary (long real assets, short duration); -1 = the opposite.
        side = float(breakeven)
        target = dict(cash)
        for ticker in REAL_ASSETS:
            target[ticker] = side * REAL_WEIGHT
        for ticker in DURATION_ASSETS:
            target[ticker] = -side * DURATION_WEIGHT
        return target

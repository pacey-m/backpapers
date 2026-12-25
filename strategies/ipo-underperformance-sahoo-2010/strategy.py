"""IPO aftermarket underperformance: long the market, short recent listings.

Paper: Sahoo, S. and Rajib, P. (2010), "After Market Pricing Performance of
Initial Public Offerings (IPOs): Indian IPO Market 2002-2006", Vikalpa: The
Journal for Decision Makers 35(4). doi:10.1177/0256090920100403

Rules (meta.json "rules"):
1. At the last session of each month, set the portfolio to +50% of NAV in SPY
   (the market benchmark) and -50% of NAV in IPO (the basket of recently listed
   companies).
2. There is no timing filter: the spread is held in every month, and the weights
   are reset to +50% / -50% at each month-end.
3. If either ETF has no price on the decision date, hold no position in both.
4. The remaining capital stays in cash.

Implementation notes
* The target weights are returned on every call (never None), so drifted
  positions are reset to +50% / -50% at each month-end.
* The engine's one forced initial decision, two sessions before OOS_START, is
  not a month-end. It gets the same target, since the spread has no timing
  filter and should be held from the start of the backtest.
* "No price" means a missing close in the decision date's row.
* No history is needed, so lookback is a single session.
* Cash and the cost of the short position are handled by the engine.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
NEW_ISSUES = "IPO"
LEG = 0.50


class Strategy(BaseStrategy):
    universe = ["SPY", "IPO"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.iloc[-1]
        if pd.isna(close[MARKET]) or pd.isna(close[NEW_ISSUES]):
            return {MARKET: 0.0, NEW_ISSUES: 0.0}
        return {MARKET: LEG, NEW_ISSUES: -LEG}

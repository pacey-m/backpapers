"""Intermediary stress timing of credit and MBS risk premia.

Paper: Haddad, V. and Muir, T. (2021), "Do Intermediaries Matter for Aggregate
Asset Prices?", The Journal of Finance. doi:10.1111/jofi.13086

Rules (meta.json "rules"):
1. At each month-end, compute the intermediary proxy: the 126-session total
   return of XLF minus the 126-session total return of SPY, from adjusted closes.
2. If the proxy is below zero (financials lagging the market, so intermediaries
   are weak), set target weights HYG +0.5, MBB +0.5, IEF -1.0.
3. Otherwise hold no position in any instrument (all weights 0, cash earns
   nothing).
4. XLF and SPY always have weight 0.
5. Expected to be out of the market roughly half the time. Trades execute at
   the next session's close.

Implementation notes
* The 126-session return is close[t] / close[t-126] - 1, using the decision
  date's adjusted close (the month-end close) and the close 126 sessions
  earlier, so 127 rows are needed.
* With fewer than 127 rows of history, or a non-finite proxy, all weights are 0.
* A proxy of exactly 0 counts as "not weak" (all weights 0).
* The engine's forced first decision is not a month-end; there the latest
  close stands in for the month-end close.
* Gross exposure in the stress state is 0.5 + 0.5 + 1.0 = 2.0, the engine cap.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 126
STRESS_WEIGHTS = {"HYG": 0.5, "MBB": 0.5, "IEF": -1.0}


class Strategy(BaseStrategy):
    universe = ["XLF", "SPY", "HYG", "MBB", "IEF"]
    rebalance = "M"
    lookback = 150

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if len(prices) < WINDOW + 1:
            return flat
        now = prices.iloc[-1]
        then = prices.iloc[-(WINDOW + 1)]
        proxy = float(now["XLF"] / then["XLF"] - now["SPY"] / then["SPY"])
        if not math.isfinite(proxy) or proxy >= 0.0:
            return flat
        out = dict(flat)
        out.update({t: float(w) for t, w in STRESS_WEIGHTS.items()})
        return out

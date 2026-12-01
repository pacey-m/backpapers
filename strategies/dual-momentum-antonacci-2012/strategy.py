"""Dual momentum (Global Equities Momentum).

Paper: Antonacci, G. (2012), "Risk Premia Harvesting Through Dual Momentum",
SSRN working paper 2042750. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2042750

Rules (meta.json "rules"):
1. At each month-end, compute the total return over the past 252 sessions for
   SPY, EFA and BIL.
2. If SPY's 12-month return is greater than BIL's, hold 100% in whichever of SPY
   or EFA has the higher 12-month return (SPY on an exact tie).
3. Otherwise, hold 100% in AGG.
4. BIL is never held; it only serves as the cash hurdle.

lookback = 300 sessions (253 are needed for the 252-session return).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_SESSIONS = 252


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "AGG", "BIL"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        ret = prices.iloc[-1] / prices.iloc[-1 - MOM_SESSIONS] - 1.0
        if ret["SPY"] > ret["BIL"]:
            pick = "SPY" if ret["SPY"] >= ret["EFA"] else "EFA"
        else:
            pick = "AGG"
        return {pick: 1.0}

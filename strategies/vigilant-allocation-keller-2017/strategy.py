"""Vigilant Asset Allocation (VAA-G4).

Source: Wouter J. Keller, Jan Willem Keuning (2017), "Breadth Momentum and Vigilant Asset
Allocation (VAA): Winning More by Losing Less".

Rules (meta.json "rules"):
1. On the last session of each month, score each fund: 12 times its 1-month return, plus 4 times
   the 3-month, 2 times the 6-month and 1 times the 12-month return.
2. If SPY, EFA, EEM and AGG all score above zero, hold the one with the highest score.
3. Otherwise hold the highest scoring of LQD, IEF and SHY.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

OFFENSE = ["SPY", "EFA", "EEM", "AGG"]
DEFENSE = ["LQD", "IEF", "SHY"]


def month_ends(prices: pd.DataFrame) -> pd.DataFrame:
    """The last close of each calendar month; the latest close is the current month's."""
    return prices.groupby(prices.index.to_period("M")).last()


class Strategy(BaseStrategy):
    universe = ['SPY', 'EFA', 'EEM', 'AGG', 'LQD', 'IEF', 'SHY']
    rebalance = "M"
    lookback = 290

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        m = month_ends(prices)
        now = m.iloc[-1]
        score = sum(k * (now / m.iloc[-1 - 12 // k] - 1) for k in (12, 4, 2, 1))
        pool = OFFENSE if (score[OFFENSE] > 0).all() else DEFENSE
        best = max(pool, key=lambda t: score[t])
        return {t: 1.0 if t == best else 0.0 for t in self.universe}

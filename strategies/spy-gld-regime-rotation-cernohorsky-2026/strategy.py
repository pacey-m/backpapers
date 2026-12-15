"""Regime-aware SPY/GLD rotation.

Paper: Cernohorsky, A. and Budinsky, P. (2026), "U.S. equities and gold: A
portfolio performance analysis across economic cycles", E+M Ekonomie a
Management. doi:10.15240/tul/001/2026-5-012
(The paper does not specify a trading rule; the 200-session trend switch below
is Backpapers' own operationalisation, see meta.replication.)

Rules (meta.json "rules"):
1. At each month-end, compute the 200-session simple moving average of the
   daily adjusted close for SPY and for GLD.
2. If SPY's close is above its 200-session average (risk-on regime), set target
   weights SPY = 100%, GLD = 0%.
3. Otherwise (risk-off regime): if GLD's close is above its own 200-session
   average, set GLD = 100% and SPY = 0%.
4. If neither condition holds, hold 100% cash (all weights zero).
5. Weights are held until the next month-end; trades execute at the next
   session's close.

Implementation notes
* The moving average uses the last 200 daily closes ending on (and including)
  the decision date. If a ticker has fewer than 200 valid closes, its trend
  condition is treated as not met; if neither ticker has 200 closes, the
  portfolio is all cash.
* "Above" is strict (close > SMA).
* Rule 5 is the engine's monthly rebalance and execution lag; the target is
  re-sent every month-end (an unchanged target produces no trade).
* The engine's forced initial decision, two sessions before OOS_START, is not a
  month-end; there the latest close is used as is.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_SESSIONS = 200


def _above_sma(series: pd.Series) -> bool:
    window = series.dropna().iloc[-SMA_SESSIONS:]
    if len(window) < SMA_SESSIONS:
        return False
    return bool(float(window.iloc[-1]) > float(window.mean()))


class Strategy(BaseStrategy):
    universe = ["SPY", "GLD"]
    rebalance = "M"
    lookback = 220

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if _above_sma(prices["SPY"]):
            return {"SPY": 1.0, "GLD": 0.0}
        if _above_sma(prices["GLD"]):
            return {"SPY": 0.0, "GLD": 1.0}
        return {"SPY": 0.0, "GLD": 0.0}

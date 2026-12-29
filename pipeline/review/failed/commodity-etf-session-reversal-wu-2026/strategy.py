"""Same-session reversal in commodity ETFs.

Paper: Wu, Z. and Pinsky, E. (2026), "Overnight and Daytime Returns in Commodity
ETFs: Do Session Anomalies Survive Trading Costs and Multiple Testing?",
Commodities 5, 26. doi:10.3390/commodities5040026

Rules (meta.json "rules"):
1. Trade nine ETFs: DBA, DBB, DBC, DBE, DBO, DBP, GLD, SLV and USO, each with
   its own signals.
2. Split each NYSE session t into an overnight return (open of session t divided
   by the close of session t-1, minus 1, adjusted for distributions and splits)
   and a daytime return (close of session t divided by open of session t,
   minus 1), using regular trading hours.
3. Overnight position: one minute before the close of session t (the order fills
   at the close), set each ETF's position to minus the sign of its overnight
   return of session t, the one that ended at that morning's open. Hold it until
   the next open. Long after a negative overnight return, short after a positive
   one.
4. Daytime position: at the close of session t (the order fills at the open of
   session t+1), set each ETF's position to minus the sign of its daytime return
   of session t. Hold it until the close of session t+1, when the overnight
   position replaces it.
5. If the signal return is exactly zero, or cannot be computed because a price is
   missing, the ETF is held in cash for that session.
6. Each ETF has a fixed slice of one ninth of NAV (our choice): its weight is
   +1/9, -1/9 or 0. Every order restores these target weights, including when the
   direction is unchanged. Gross exposure is at most 100% and unused capital
   stays in cash.

Implementation notes
* "close-1" sets the overnight position and "close" sets the daytime position
  (told apart by ctx.is_close). Both return all nine weights, so every order
  restores the targets.
* 30-minute bars: a session's open is the open of its first bar with a trade, and
  its close is the close of its last bar with a trade (early closes included).
  Bars with no volume are treated as missing.
* At "close-1" only the session's open and the previous session's close are used.
  At "close" the last bar of the session is complete.
* Bars are already adjusted for splits and distributions, so C(t-1) and O(t) are
  on the same basis. Signals use bar prices, never fill prices.
* lookback = 40 bars covers the current and previous sessions (13 bars each).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["DBA", "DBB", "DBC", "DBE", "DBO", "DBP", "GLD", "SLV", "USO"]
SLICE = 1.0 / 9.0


def reversal_weight(signal: float) -> float:
    """Minus the sign of the signal return, times the slice; cash if 0 or missing."""
    if not math.isfinite(signal) or signal == 0.0:
        return 0.0
    return -SLICE if signal > 0.0 else SLICE


class Strategy(BaseStrategy):
    universe = ["DBA", "DBB", "DBC", "DBE", "DBO", "DBP", "GLD", "SLV", "USO"]
    rebalance = "I"
    decision_times = ["close-1", "close"]
    bar = "30Min"
    fields = ["open", "close", "volume"]
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        traded = prices["volume"][TICKERS] > 0
        sessions = prices.index.normalize()
        # first() and last() skip missing values, separately for each ETF.
        opens = prices["open"][TICKERS].where(traded).groupby(sessions).first()
        closes = prices["close"][TICKERS].where(traded).groupby(sessions).last()

        session = ctx.time.normalize()
        if session not in opens.index:
            return {t: 0.0 for t in TICKERS}

        if ctx.is_close:
            # Daytime return of session t: sets the position for session t+1.
            signal = closes.loc[session] / opens.loc[session] - 1.0
        else:
            # Overnight return of session t: sets the position for the coming night.
            signal = opens.loc[session] / closes.shift(1).loc[session] - 1.0

        return {t: reversal_weight(float(signal[t])) for t in TICKERS}

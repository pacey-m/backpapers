"""Strict intersection of default app indicators (multi-asset ETFs).

Paper: Miao, X. (2026), "Accessibility-Driven Consensus in Trading Signals: A
Strict Intersection Approach from Global Financial Apps", Modern Economics &
Management Forum 7(6). doi:10.32629/memf.v7i6.5722

Rules (meta.json "rules"):
1. Universe: SPY, QQQ, EFA, EEM, TLT, IEF, GLD, DBC, VNQ. Decisions are made on
   each daily close (D).
2. For each ETF compute four daily-close indicators.
   (1) Trend: SMA20 against SMA50. Bullish if SMA20 > SMA50, bearish if
       SMA20 < SMA50.
   (2) MACD: EMA12 minus EMA26 of the close, with a 9-session EMA signal line.
       Bullish if MACD > signal, bearish if MACD < signal.
   (3) RSI: 14-session RSI with Wilder smoothing. Bullish if RSI > 50,
       bearish if RSI < 50.
   (4) Bollinger: 20-session SMA of the close. Bullish if close > SMA20,
       bearish if close < SMA20.
3. Consensus: bullish if all four indicators are bullish, bearish if all four
   are bearish, otherwise neutral.
4. Target weight per ETF: +1/9 if bullish, -1/9 if bearish, 0 if neutral.
   Gross exposure is at most 1.0; the rest is cash earning nothing.
5. Positions are re-evaluated every day. Orders execute at the next session's
   close under the engine's standard cost.
6. The strategy is expected to be flat in a large share of ETF-days.

Implementation notes
* Indicators are computed from the adjusted closes in the window. EMAs use
  ewm(span=..., adjust=False); Wilder RSI uses ewm(alpha=1/14, adjust=False) on
  gains and losses. If the average loss is zero, RSI is 100 (bullish).
* lookback = 300 sessions so the recursive EMAs (MACD, RSI) are well converged
  regardless of where the window starts.
* An exact tie in any indicator (e.g. SMA20 == SMA50) is neither bullish nor
  bearish, so the ETF is neutral.
* An ETF with fewer than 60 valid closes in the window gets weight 0.
* Explicit target weights are returned every day, as the rules re-evaluate
  positions daily (unchanged weights still rebalance drifted holdings).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_FAST = 20
SMA_SLOW = 50
EMA_FAST = 12
EMA_SLOW = 26
EMA_SIGNAL = 9
RSI_LEN = 14
MIN_HISTORY = 60
WEIGHT = 1.0 / 9.0


def _signal(close: pd.Series) -> int:
    """+1 if all four indicators are bullish, -1 if all bearish, else 0."""
    sma20 = float(close.iloc[-SMA_FAST:].mean())
    sma50 = float(close.iloc[-SMA_SLOW:].mean())
    last = float(close.iloc[-1])

    macd = (close.ewm(span=EMA_FAST, adjust=False).mean()
            - close.ewm(span=EMA_SLOW, adjust=False).mean())
    signal = macd.ewm(span=EMA_SIGNAL, adjust=False).mean()
    macd_diff = float(macd.iloc[-1] - signal.iloc[-1])

    delta = close.diff().iloc[1:]
    avg_gain = float(delta.clip(lower=0.0).ewm(alpha=1.0 / RSI_LEN, adjust=False).mean().iloc[-1])
    avg_loss = float((-delta.clip(upper=0.0)).ewm(alpha=1.0 / RSI_LEN, adjust=False).mean().iloc[-1])
    if avg_loss == 0.0:
        rsi = 100.0 if avg_gain > 0.0 else 50.0
    else:
        rsi = 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)

    bull = [sma20 > sma50, macd_diff > 0.0, rsi > 50.0, last > sma20]
    bear = [sma20 < sma50, macd_diff < 0.0, rsi < 50.0, last < sma20]
    if all(bull):
        return 1
    if all(bear):
        return -1
    return 0


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "EFA", "EEM", "TLT", "IEF", "GLD", "DBC", "VNQ"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                out[t] = 0.0
                continue
            close = prices[t].dropna()
            if len(close) < MIN_HISTORY or not bool(pd.notna(prices[t].iloc[-1])):
                out[t] = 0.0
                continue
            out[t] = float(_signal(close)) * WEIGHT
        return out

"""Classical technical indicator vote portfolio on BTC.

Paper: Urinson, M. (2026), "Searching Classical Technical Indicators with a
Genetic Algorithm on BTC/USD: A Methodology Whitepaper on Sample Splitting,
Monte Carlo Stress Tests and Overfitting Controls", SSRN.
doi:10.2139/ssrn.7797620

Rules (meta.json "rules"):
1. Universe: BTC-USD daily closes only. Decide every day (UTC calendar day,
   close at 24:00 UTC). Only closing prices are used, with no highs or lows.
2. Compute eight binary bullish signals (1 if true, else 0) from the closes up
   to and including the decision day.
3. S1: close > simple moving average of the last 50 closes.
4. S2: EMA(12) of close > EMA(26) of close (MACD line > 0), with EMAs computed
   recursively with span parameters 12 and 26 over all available history in
   the window.
5. S3: Wilder RSI(14) of closes > 50.
6. S4: close > midpoint of the highest and lowest closes of the last 55 days
   (Donchian-style channel midpoint).
7. S5: 20-day rate of change, close/close[-20] - 1, > 0.
8. S6: stochastic %K(14) computed on closes,
   (close - min of last 14 closes)/(max - min), > 0.5.
9. S7: Bollinger %B with a 20-day SMA and 2 standard deviations (sample std)
   > 0.5, which is equivalent to close > the 20-day SMA.
10. S8: Aroon(25) on closes: days since the highest close within the last 26
    closes < days since the lowest close within the same window
    (up-Aroon > down-Aroon).
11. Target weight in BTC-USD = (number of bullish signals)/8, between 0 and 1.
    The rest of the capital is held in cash earning nothing. No shorting and
    no leverage.
12. The strategy is expected to be fully out of the market (weight 0) for a
    substantial part of the time, roughly a third of the days, and partially
    invested at other times.
13. Execution at the next session's close per engine convention. Rebalance only
    when the target weight changes by more than 0.05 from the current weight,
    to limit turnover costs.

Implementation notes
* Rule 12 is a description of expected behaviour, not a trading rule; nothing
  is coded for it.
* Fewer than 60 valid closes: the target is 0.
* EMAs use pandas ewm(span, adjust=False) over the whole window (lookback 200
  days). Wilder RSI uses ewm(alpha=1/14, adjust=False) on daily gains and
  losses; RSI > 50 is tested as average gain > average loss (both zero -> 0).
* "Last 55 days" (S4), "last 50/20/14 closes" (S1, S7, S6) include the
  decision day's close. close[-20] in S5 is the close 20 days before t.
* S6 = 0 when max == min over the 14 closes.
* S8: the window is the current close plus the 25 before it (26 values); on a
  tie, the earliest occurrence of the high/low is used (numpy argmax/argmin).
* Rebalance threshold: the current weight is ctx.holdings (drifted). Trade when
  |target - current| > 0.05, or when moving to or from exactly 0; otherwise
  return None (no trade).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
MIN_HISTORY = 60
SMA_LONG = 50
EMA_FAST = 12
EMA_SLOW = 26
RSI_N = 14
DONCHIAN_N = 55
ROC_N = 20
STOCH_N = 14
BOLL_N = 20
AROON_N = 25
N_SIGNALS = 8
THRESHOLD = 0.05


def _target(close: pd.Series) -> float:
    if len(close) < MIN_HISTORY:
        return 0.0
    c = float(close.iloc[-1])
    signals = 0

    # S1: close > SMA(50)
    signals += int(c > float(close.iloc[-SMA_LONG:].mean()))

    # S2: EMA(12) > EMA(26)
    ema_fast = float(close.ewm(span=EMA_FAST, adjust=False).mean().iloc[-1])
    ema_slow = float(close.ewm(span=EMA_SLOW, adjust=False).mean().iloc[-1])
    signals += int(ema_fast > ema_slow)

    # S3: Wilder RSI(14) > 50
    diff = close.diff().iloc[1:]
    gain = float(diff.clip(lower=0.0).ewm(alpha=1.0 / RSI_N, adjust=False).mean().iloc[-1])
    loss = float((-diff).clip(lower=0.0).ewm(alpha=1.0 / RSI_N, adjust=False).mean().iloc[-1])
    signals += int(gain > loss)

    # S4: close > Donchian(55) midpoint
    win = close.iloc[-DONCHIAN_N:]
    signals += int(c > (float(win.max()) + float(win.min())) / 2.0)

    # S5: 20-day rate of change > 0
    signals += int(c / float(close.iloc[-ROC_N - 1]) - 1.0 > 0.0)

    # S6: stochastic %K(14) on closes > 0.5
    win = close.iloc[-STOCH_N:]
    hi, lo = float(win.max()), float(win.min())
    if hi > lo:
        signals += int((c - lo) / (hi - lo) > 0.5)

    # S7: Bollinger %B > 0.5  <=>  close > SMA(20)
    signals += int(c > float(close.iloc[-BOLL_N:].mean()))

    # S8: Aroon(25): days since high < days since low
    win = close.iloc[-(AROON_N + 1):].to_numpy()
    last = len(win) - 1
    since_high = last - int(np.argmax(win))
    since_low = last - int(np.argmin(win))
    signals += int(since_high < since_low)

    return signals / N_SIGNALS


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 200

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna()
        target = float(_target(close))
        current = float(ctx.holdings.get(TICKER, 0.0))
        if target == current:
            return None
        moving_to_or_from_zero = (target == 0.0) != (current == 0.0)
        if moving_to_or_from_zero or abs(target - current) > THRESHOLD:
            return {TICKER: target}
        return None

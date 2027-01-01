"""Monthly RSI 30/70 rule on MENA equity markets.

Paper: Hemdan, M. M. (2026), "Testing Weak-Form Market Efficiency in MENA Equity
Markets: Evidence from Traditional Econometrics and Machine Learning
Approaches", Arado Business Journal 2(1), 171-196. doi:10.64190/abj.2026.82

Rules (meta.json "rules"):
1. The portfolio has five equal slices of 20% (our choice), one each for KSA
   (Saudi Arabia), EIS (Israel), QAT (Qatar), UAE (United Arab Emirates) and KWT
   (Kuwait). Each slice follows its own signal.
2. On the last session of each month, compute each ETF's 14-period Relative
   Strength Index on month-end closes with Wilder's smoothing: start the average
   gain and average loss as the simple means of the first 14 monthly changes in
   the available history, then update each as (previous average x 13 + current
   gain or loss) / 14. RSI = 100 - 100 / (1 + average gain / average loss). An
   ETF without 15 month-end closes has no RSI and its slice stays in cash.
3. If a slice is in cash and its month-end RSI is below 30, buy that ETF with
   the 20% slice.
4. If a slice is invested and its month-end RSI is above 70, sell it to cash.
   Otherwise keep the slice as it is, invested or in cash. There are no short
   positions, and the strategy is expected to be in cash much more than a third
   of the time.

Implementation notes
* "Available history" is the price window. lookback = 600 sessions (about 28
  month-ends) gives Wilder's recursion room to run after its 14-change start.
  Because every ETF must fill the window, KWT (listed 2020) moves the start of
  the backtest to about early 2023, later than the late 2021 estimated in
  meta.json, which allows only for the 15 month-ends needed for a first RSI.
* Month-end closes are the last available close of each calendar month.
* The engine's forced first decision is usually not a month-end. There the
  unfinished month is dropped and the rule is replayed over all month-end RSI
  values in the window, starting from cash. On month-end decisions a slice is
  invested if it is currently held, and only the latest RSI is applied. (If the
  first decision happens to be a month-end, only the latest RSI is applied.)
* If the average loss is 0, RSI = 100; if both averages are 0, RSI = 50.
* Comparisons are strict (< 30, > 70).
* An invested slice keeps a target weight of 0.20, so it is reset to 20% at each
  month-end.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PERIOD = 14
ENTRY_BELOW = 30.0
EXIT_ABOVE = 70.0
SLICE = 0.20


def _rsi(avg_gain: float, avg_loss: float) -> float:
    if avg_loss == 0.0:
        return 50.0 if avg_gain == 0.0 else 100.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


def _wilder_rsi(closes: pd.Series) -> list[float]:
    """RSI at each month-end from the 15th close on (empty if fewer closes)."""
    changes = np.diff(closes.to_numpy(dtype=float))
    if len(changes) < PERIOD:
        return []
    gains = np.maximum(changes, 0.0)
    losses = np.maximum(-changes, 0.0)
    avg_gain = float(gains[:PERIOD].mean())
    avg_loss = float(losses[:PERIOD].mean())
    values = [_rsi(avg_gain, avg_loss)]
    for gain, loss in zip(gains[PERIOD:], losses[PERIOD:]):
        avg_gain = (avg_gain * (PERIOD - 1) + float(gain)) / PERIOD
        avg_loss = (avg_loss * (PERIOD - 1) + float(loss)) / PERIOD
        values.append(_rsi(avg_gain, avg_loss))
    return values


def _invested_after(invested: bool, rsi: float) -> bool:
    if invested:
        return not rsi > EXIT_ABOVE
    return rsi < ENTRY_BELOW


class Strategy(BaseStrategy):
    universe = ["KSA", "EIS", "QAT", "UAE", "KWT"]
    rebalance = "M"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if not ctx.is_month_end:
            month_end = month_end.iloc[:-1]

        target: dict[str, float] = {}
        for ticker in self.universe:
            values = _wilder_rsi(month_end[ticker].dropna())
            if not values:
                target[ticker] = 0.0
                continue
            if ctx.is_month_end:
                held = ctx.holdings.get(ticker, 0.0) > 0.0
                invested = _invested_after(held, values[-1])
            else:
                invested = False
                for value in values:
                    invested = _invested_after(invested, value)
            target[ticker] = SLICE if invested else 0.0
        return target

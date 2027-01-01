"""Monthly RSI 30/70 rule on MENA equity markets.

Paper: Hemdan, M. M. (2026), "Testing Weak-Form Market Efficiency in MENA Equity
Markets: Evidence from Traditional Econometrics and Machine Learning
Approaches", Arado Business Journal 2(1), 171-196. doi:10.64190/abj.2026.82

Rules (meta.json "rules"):
1. The portfolio has five equal slices of 20%, one per country ETF (EIS, KSA,
   UAE, QAT, KWT), each traded independently by the same RSI rule (equal slices
   are our choice; the paper tests each market on its own).
2. On the last session of each month, take each ETF's month-end closes in the
   available history and compute the 14-month RSI with Wilder's smoothing: the
   first average gain and average loss are simple means of the first 14 monthly
   changes, and each later average is (13 x previous average + current gain or
   loss) / 14. RSI = 100 - 100 / (1 + average gain / average loss). At least 15
   month-end closes are needed; an ETF with fewer is not held.
3. Each slice is long or in cash, never short. An RSI below 30 is a buy signal
   and an RSI above 70 is an exit signal. The slice is invested if the most
   recent of these signals was a buy, and in cash if it was an exit. Between 30
   and 70 the previous state is kept, and a slice that has had no signal stays
   in cash.
4. The state decided from a month-end close applies to the following month:
   trades are made at the next session's close and held until a later month-end
   changes the state. Invested slices are reset to 20% at each month-end (our
   choice), and the capital of slices in cash stays uninvested. Monthly signals
   below 30 are rare, so the portfolio is expected to be largely in cash.

Implementation notes
* "Available history" is the engine's window: lookback = 700 sessions, about 33
  months. The RSI is seeded at the start of that window and the signals are
  replayed over every month-end in it that has an RSI.
* If the window holds no signal, the current state is kept: an ETF that is held
  stays invested, and one that is not held stays in cash.
* The engine starts the backtest only when every ETF has a full window of
  prices. With KWT starting in September 2020, a 700-session window puts the
  start around mid-2023, later than the late-2021 date in meta's deviations
  (which would leave only about 15 months of history for the RSI).
* Month-end closes are the last close of each calendar month. On the engine's
  forced initial decision, which need not be a month-end, the unfinished month
  is left out.
* If the average loss is 0, RSI is 100 when the average gain is positive and 50
  when both are 0. The thresholds are strict inequalities.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RSI_MONTHS = 14
BUY_BELOW = 30.0
EXIT_ABOVE = 70.0
SLICE = 0.20


def _rsi(avg_gain: float, avg_loss: float) -> float:
    if avg_loss == 0.0:
        return 100.0 if avg_gain > 0.0 else 50.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


def _latest_signal(closes: np.ndarray) -> bool | None:
    """True if the latest signal was a buy, False if an exit, None if no signal."""
    changes = np.diff(closes)
    gains = np.maximum(changes, 0.0)
    losses = np.maximum(-changes, 0.0)
    avg_gain = float(gains[:RSI_MONTHS].mean())
    avg_loss = float(losses[:RSI_MONTHS].mean())
    signal: bool | None = None
    for i in range(RSI_MONTHS - 1, len(changes)):
        if i >= RSI_MONTHS:
            avg_gain = ((RSI_MONTHS - 1) * avg_gain + float(gains[i])) / RSI_MONTHS
            avg_loss = ((RSI_MONTHS - 1) * avg_loss + float(losses[i])) / RSI_MONTHS
        rsi = _rsi(avg_gain, avg_loss)
        if rsi < BUY_BELOW:
            signal = True
        elif rsi > EXIT_ABOVE:
            signal = False
    return signal


class Strategy(BaseStrategy):
    universe = ["EIS", "KSA", "UAE", "QAT", "KWT"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if not ctx.is_month_end:
            month_end = month_end.iloc[:-1]

        target: dict[str, float] = {}
        for ticker in self.universe:
            closes = month_end[ticker].dropna().to_numpy(dtype=float)
            if len(closes) < RSI_MONTHS + 1:
                target[ticker] = 0.0
                continue
            signal = _latest_signal(closes)
            if signal is None:
                invested = ctx.holdings.get(ticker, 0.0) > 0.0
            else:
                invested = signal
            target[ticker] = SLICE if invested else 0.0
        return target

"""Monthly RSI oversold/overbought rule on MENA country ETFs.

Paper: Hemdan, M. M. (2026), "Testing Weak-Form Market Efficiency in MENA Equity
Markets: Evidence from Traditional Econometrics and Machine Learning
Approaches", Arado Business Journal 2(1), 171-196. doi:10.64190/abj.2026.82

Rules (meta.json "rules"):
1. Trade five ETFs (EIS, KSA, KWT, QAT, UAE), each treated as a separate market
   with its own signal and a fixed slice of 20% of NAV (equal slices are our
   choice). Decide on the last session of each month.
2. For each ETF, use monthly data: the adjusted close on the last session of each
   calendar month, including the decision date, and the changes from one
   month-end close to the next.
3. Compute Wilder's 14-period RSI on those monthly changes. Seed the average gain
   and average loss with the simple means of the first 14 monthly gains and
   losses in the available history, then update each as
   (13 x previous average + current value) / 14.
   RSI = 100 - 100 / (1 + average gain / average loss); it is 100 if the average
   loss is zero (our choice of seeding and edge case). An ETF with fewer than 15
   month-end closes has no signal and its slice stays in cash.
4. Buy signal: a month-end RSI below 30 puts that ETF's slice long at 20% of NAV.
5. Exit signal: a month-end RSI above 70 sells the slice to cash. No short
   position is taken.
6. When the latest RSI is between 30 and 70, keep the state set by the most
   recent earlier signal: replay the month-end RSI values in the available
   history and hold the slice if the last value outside the 30-70 band was below
   30, or keep it in cash if it was above 70. If the history holds no such value,
   keep the current holding (cash if none). No stops or other filters.

Implementation notes
* "Available history" is the engine's window of lookback = 700 sessions (about 33
  months). The Wilder smoothing is seeded afresh within that window on each call.
* Month-end closes are the last available close of each calendar month, after
  dropping missing values for that ETF. The engine's one forced initial decision
  is not a month-end; there the latest close stands in for the month-end close.
* If the average gain and the average loss are both zero, RSI is taken as 50.
* The thresholds are strict (below 30, above 70).
* A held slice has a target weight of 20%, also when it is kept only because the
  history holds no signal ("current holding" = a non-zero position now). Idle
  slices are not redistributed.
* KWT started trading in 2020, so the backtest starts later (the engine's "late
  start").
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RSI_PERIOD = 14
OVERSOLD = 30.0
OVERBOUGHT = 70.0
SLICE = 0.20


def _rsi_value(avg_gain: float, avg_loss: float) -> float:
    if avg_loss == 0.0:
        return 50.0 if avg_gain == 0.0 else 100.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


def _wilder_rsi(closes: pd.Series) -> list[float]:
    """Wilder RSI values, oldest first; empty with fewer than 15 closes."""
    changes = np.diff(closes.to_numpy(dtype=float))
    if len(changes) < RSI_PERIOD:
        return []
    gains = np.maximum(changes, 0.0)
    losses = np.maximum(-changes, 0.0)
    avg_gain = float(gains[:RSI_PERIOD].mean())
    avg_loss = float(losses[:RSI_PERIOD].mean())
    values = [_rsi_value(avg_gain, avg_loss)]
    for gain, loss in zip(gains[RSI_PERIOD:], losses[RSI_PERIOD:]):
        avg_gain = ((RSI_PERIOD - 1) * avg_gain + float(gain)) / RSI_PERIOD
        avg_loss = ((RSI_PERIOD - 1) * avg_loss + float(loss)) / RSI_PERIOD
        values.append(_rsi_value(avg_gain, avg_loss))
    return values


class Strategy(BaseStrategy):
    universe = ["EIS", "KSA", "KWT", "QAT", "UAE"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for ticker in self.universe:
            daily = prices[ticker].dropna()
            month_end = daily.groupby(daily.index.to_period("M")).last()
            rsi = _wilder_rsi(month_end)
            if not rsi:
                target[ticker] = 0.0
                continue
            # The most recent month-end RSI outside the band sets the state.
            signal = next(
                (v for v in reversed(rsi) if v < OVERSOLD or v > OVERBOUGHT),
                None,
            )
            if signal is None:
                held = ctx.holdings.get(ticker, 0.0) != 0.0
            else:
                held = signal < OVERSOLD
            target[ticker] = SLICE if held else 0.0
        return target

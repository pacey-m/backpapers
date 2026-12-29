"""Monthly RSI 30/70 rule on multi-asset futures.

Paper: Hemdan, M. M. (2026), "Testing Weak-Form Market Efficiency in MENA Equity
Markets: Evidence from Traditional Econometrics and Machine Learning
Approaches", Arado Business Journal 2(1), 171-196. doi:10.64190/abj.2026.82

Rules (meta.json "rules"):
1. Trade twelve futures (ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F,
   6E=F, 6J=F, 6A=F), each treated independently with a fixed slice of 1/12 of
   NAV (our choice).
2. At the last session of each month, build each market's series of month-end
   closes from the history available, using only data up to and including that
   date.
3. Compute a 14-month RSI with Wilder's smoothing on monthly percentage changes.
   Seed the average gain and average loss with the simple means of the first 14
   monthly gains and losses (losses taken as positive numbers, a non-move
   counting as zero). Then update each as (previous average x 13 + current
   value) / 14. RSI = 100 - 100 / (1 + average gain / average loss).
4. Buy signal: if the month-end RSI is below 30, hold the market long with a
   weight of +1/12.
5. Sell or exit signal: if the month-end RSI is above 70, set the market's weight
   to 0. No short position is taken (our choice).
6. If the RSI is between 30 and 70 inclusive, keep the previous state: long if
   the latest signal was a buy, flat if it was an exit or if there has been no
   signal yet (our choice). Each market is expected to be flat well over a third
   of the time.
7. Signals are formed on the month-end close and applied to later returns only.
   Long positions are reset to 1/12 at each monthly rebalance, and unused slices
   stay in cash (our choice).

Implementation notes
* A month-end close is the last available close of each calendar month in the
  window; the decision date's close is the current month's point. (This also
  applies to the engine's forced initial decision, which is not a month-end.)
* The first RSI needs 15 month-end closes; with fewer the market is flat.
* If the average loss is 0 and the average gain is positive, RSI = 100. If both
  are 0, RSI = 50.
* The state is found by replaying the RSI month by month over the window and
  taking the latest signal. If the window holds no signal, a market already held
  stays long (so an older buy is not lost as the window rolls); otherwise it is
  flat.
* lookback = 700 sessions (about 33 month-ends). The RSI is seeded at the start
  of this rolling window, so its values can differ slightly from those of a
  longer history.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RSI_MONTHS = 14
BUY_BELOW = 30.0
EXIT_ABOVE = 70.0
SLICE = 1.0 / 12.0


def _rsi(avg_gain: float, avg_loss: float) -> float:
    if avg_loss == 0.0:
        return 100.0 if avg_gain > 0.0 else 50.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


def _latest_signal(closes: np.ndarray) -> bool | None:
    """True = latest signal was a buy, False = an exit, None = no signal."""
    changes = closes[1:] / closes[:-1] - 1.0
    gains = np.maximum(changes, 0.0)
    losses = np.maximum(-changes, 0.0)

    avg_gain = float(gains[:RSI_MONTHS].mean())
    avg_loss = float(losses[:RSI_MONTHS].mean())
    signal: bool | None = None
    for i in range(RSI_MONTHS - 1, len(changes)):
        # The first RSI uses the seed averages; later months are smoothed.
        if i >= RSI_MONTHS:
            avg_gain = (avg_gain * (RSI_MONTHS - 1) + float(gains[i])) / RSI_MONTHS
            avg_loss = (avg_loss * (RSI_MONTHS - 1) + float(losses[i])) / RSI_MONTHS
        rsi = _rsi(avg_gain, avg_loss)
        if rsi < BUY_BELOW:
            signal = True
        elif rsi > EXIT_ABOVE:
            signal = False
    return signal


class Strategy(BaseStrategy):
    universe = [
        "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F",
        "ZC=F", "ZS=F", "LE=F", "6E=F", "6J=F", "6A=F",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for ticker in self.universe:
            series = prices[ticker].dropna()
            month_end = series.groupby(series.index.to_period("M")).last()
            if len(month_end) < RSI_MONTHS + 1:
                target[ticker] = 0.0
                continue
            signal = _latest_signal(month_end.to_numpy(dtype=float))
            if signal is None:
                is_long = ctx.holdings.get(ticker, 0.0) > 0.0
            else:
                is_long = signal
            target[ticker] = SLICE if is_long else 0.0
        return target

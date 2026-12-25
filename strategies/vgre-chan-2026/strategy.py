"""Volume-Confirmed Golden Ratio Risk Overlay on the Nasdaq-100 (vGRE).

Paper: Chan, L. CWJ and Wong, W.-K. (2026), "Volume-Weighted Golden Ratio
Estimator (vGRE) for Drawdown and Tail-Risk Control in Wealth Management
Portfolios", Advances in Decision Sciences. doi:10.47654/ijwm-v2y2026p1-23

Rules (meta.json "rules"):
1. Data: 30-minute regular-hours bars of QQQ (high, low, close, volume).
   Decisions are made at the end of each bar: 10:00, 10:30, 11:00, 11:30, 12:00,
   12:30, 13:00, 13:30, 14:00, 14:30, 15:00, 15:30 and the close. Orders fill one
   minute after the decision, and an order decided at the close fills at the
   next session's open.
2. Swing range: for each completed bar, H is the highest high and L the lowest
   low of the last 65 bars, including that bar (about five sessions). The swing
   position is p = (close - L) / (H - L). If H equals L, the bar gives no signal.
3. Volume confirmation: a bar is confirmed if its volume is at least 1.0 times
   the average volume of the bars with the same time of day in the previous 20
   sessions that have such a bar (the current session excluded).
4. Exit signal: a confirmed bar with p < 0.382.
5. Entry signal: a confirmed bar with p > 0.618.
6. State: hold the position set by the most recent signal. Unconfirmed bars and
   confirmed bars with p from 0.382 to 0.618 change nothing. If no signal has
   occurred yet in the available history, the state is long.
7. Weights: 100% of NAV in QQQ when the state is long, 0% (cash) after an exit
   signal. No short positions and no leverage.

Implementation notes
* The state is rebuilt from the price window on every call. "Available history"
  is that window of 700 bars (about 54 full sessions).
* A bar can give a signal only once the window holds 65 bars of range history
  (including it) and 20 earlier bars with the same time of day.
* Bars are labelled by their end time of day. Each session has at most one bar
  per label, so the previous 20 bars with a label are the previous 20 sessions
  that have such a bar.
* An order is sent only when the target differs from the current position, so
  weight drift is never traded.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
RANGE_BARS = 65
VOLUME_SESSIONS = 20
VOLUME_MULTIPLE = 1.0
EXIT_LEVEL = 0.382
ENTRY_LEVEL = 0.618


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    lookback = 700
    decision_times = [
        "10:00", "10:30", "11:00", "11:30", "12:00", "12:30", "13:00",
        "13:30", "14:00", "14:30", "15:00", "15:30", "close",
    ]
    bar = "30Min"
    fields = ["high", "low", "close", "volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        high = prices["high"][TICKER]
        low = prices["low"][TICKER]
        close = prices["close"][TICKER]
        volume = prices["volume"][TICKER]

        swing_high = high.rolling(RANGE_BARS).max()
        swing_low = low.rolling(RANGE_BARS).min()
        width = swing_high - swing_low
        position = (close - swing_low) / width.where(width > 0.0)

        time_of_day = prices.index.hour * 60 + prices.index.minute
        usual_volume = volume.groupby(time_of_day).transform(
            lambda v: v.shift(1).rolling(VOLUME_SESSIONS).mean()
        )
        confirmed = volume >= VOLUME_MULTIPLE * usual_volume

        entry = (confirmed & (position > ENTRY_LEVEL)).to_numpy()
        exit_ = (confirmed & (position < EXIT_LEVEL)).to_numpy()
        signals = np.where(entry, 1.0, np.where(exit_, 0.0, np.nan))
        signals = signals[~np.isnan(signals)]
        go_long = bool(signals[-1] == 1.0) if signals.size else True

        is_long = ctx.holdings.get(TICKER, 0.0) > 0.0
        if go_long == is_long:
            return None
        return {TICKER: 1.0 if go_long else 0.0}

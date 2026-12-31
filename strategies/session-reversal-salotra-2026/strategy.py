"""Twice-daily growth-value reversal of the same session a day earlier.

Paper: Salotra, G. and Pinsky, E. (2026), "Inertia or Reversal? Cost-Aware
Optimization of Growth-Value Rotation with Exchange-Traded Funds", Risks 14,
262. doi:10.3390/risks14110262

Rules (meta.json "rules"):
1. Universe: six growth/value pairs, IWF/IWD, IWP/IWS, IWO/IWN, IVW/IVE, IJK/IJJ
   and IJT/IJS. Each pair gets a fixed slice of 1/6 of NAV, held long only and
   entirely in one of its two ETFs, so the portfolio is fully invested with no
   shorting or leverage.
2. Daytime position (open to close): decide at "close", after the day's last
   bar, so the order fills at the next session's open. The signal is each pair's
   daytime spread of the day just ended.
3. Overnight position (close to next open): decide at "close-1", so the order
   fills at today's close. The signal is each pair's latest completed overnight
   spread, from the previous session's close to today's open.
4. Reversal direction at both decision times: if the pair's spread is positive
   (value did better), put the whole 1/6 slice in the growth ETF. If it is
   negative (growth did better), put the whole slice in the value ETF.
5. The daytime return is the day's close divided by its regular-session open,
   minus 1. The overnight return is the day's regular-session open divided by
   the previous session's close, minus 1. Each spread is the value ETF's return
   minus the growth ETF's return.
6. If a pair's spread is exactly zero or cannot be computed, keep that pair's
   current holding. Before a pair has had any non-zero signal, hold its slice
   half in growth and half in value.

Implementation notes
* 1-minute bars. A session's open is the open of the ETF's first available bar
  that day; its close is the close of the ETF's last available bar that day
  (so early-close days use their own last bar).
* A spread counts as zero if its absolute value is below 1e-12.
* "Keep" returns None for both ETFs of the pair: nothing is traded, so that
  slice drifts with its price until the pair's next non-zero signal.
* A pair with no position and no usable signal is started half and half.
* lookback = 700 bars covers all of the current session (at most 390 bars) and
  at least the last 310 minutes of the previous one.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

# (growth, value)
PAIRS = [
    ("IWF", "IWD"),
    ("IWP", "IWS"),
    ("IWO", "IWN"),
    ("IVW", "IVE"),
    ("IJK", "IJJ"),
    ("IJT", "IJS"),
]
SLICE = 1.0 / 6.0
ZERO_TOL = 1e-12


class Strategy(BaseStrategy):
    universe = [
        "IWF", "IWD", "IWP", "IWS", "IWO", "IWN",
        "IVW", "IVE", "IJK", "IJJ", "IJT", "IJS",
    ]
    rebalance = "I"
    decision_times = ["close-1", "close"]
    bar = "1Min"
    fields = ["open", "close"]
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        returns = self._session_returns(prices, ctx.is_close)

        target: dict[str, float | None] = {}
        for growth, value in PAIRS:
            spread = float(returns[value] - returns[growth])
            if math.isfinite(spread) and abs(spread) >= ZERO_TOL:
                value_won = spread > 0.0
                target[growth] = SLICE if value_won else 0.0
                target[value] = 0.0 if value_won else SLICE
            elif growth in ctx.holdings or value in ctx.holdings:
                target[growth] = None
                target[value] = None
            else:
                target[growth] = SLICE / 2.0
                target[value] = SLICE / 2.0
        return target

    def _session_returns(self, prices: pd.DataFrame, daytime: bool) -> pd.Series:
        """Latest daytime (open to close) or overnight (close to open) returns."""
        days = prices.index.normalize()
        current = days == days[-1]
        opens = prices["open"]
        closes = prices["close"]
        session_open = opens[current].bfill().iloc[0]

        if daytime:
            session_close = closes[current].ffill().iloc[-1]
            return session_close / session_open - 1.0

        earlier = days[days < days[-1]]
        if len(earlier) == 0:
            return pd.Series(float("nan"), index=closes.columns)
        previous_close = closes[days == earlier[-1]].ffill().iloc[-1]
        return session_open / previous_close - 1.0

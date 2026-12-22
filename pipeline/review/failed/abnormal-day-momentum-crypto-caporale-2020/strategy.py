"""Intraday momentum on crypto abnormal-return days.

Paper: Caporale, G. M. and Plastun, A. (2020), "Momentum effects in the
cryptocurrency market after one-day abnormal returns", Financial Markets and
Portfolio Management 34, 251-266. doi:10.1007/s11408-020-00357-1

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, LTC-USD, 60-minute bars, UTC sessions. Decision
   times are 00:01, 14:00 and close (24:00 UTC).
2. At 00:01 UTC, compute for each coin the mean (m) and standard deviation (s)
   of its daily open-to-close returns (close/open - 1) over the previous 90
   completed UTC days. Use k = 2 for BTC-USD and k = 1.5 for ETH-USD and LTC-USD.
3. At 14:00 UTC, compute each coin's return from that day's 00:00 UTC open to
   the 14:00 price.
4. If that return is above m + k*s, go long the coin at 1/3 of NAV. If it is
   below m - k*s, go short the coin at 1/3 of NAV. Otherwise hold no position
   in it.
5. At the close decision (24:00 UTC), set all weights to 0. Positions are never
   held overnight.
6. At 00:01 and any other time, hold the target weights set at the most recent
   decision. Total gross exposure is at most 1.

Implementation notes
* The strategy keeps no state, so m and s are computed at the 14:00 decision
  from the 90 completed UTC days before today. These are the same values that
  would be computed at 00:01, because today is not yet complete. The 00:01
  decision returns None: the most recent decision was the close, which left
  the portfolio flat.
* Each bar is assigned to the UTC day in which it starts (bar end time minus
  60 minutes, normalised), so the bar ending at 24:00 belongs to the day it
  closes. A day's open is the open of its first bar and its close is the close
  of its last bar. Today's 14:00 price is the close of the latest completed bar
  of today (the bar ending 14:00).
* s is the sample standard deviation (ddof=1). The first day in the window may
  be partial, so it is dropped. A coin with fewer than 90 completed days, or
  with no bars yet today, gets no position.
* Only the 14:00 decision can open positions, so each coin triggers at most
  once a day. Untriggered coins get weight 0.
* At the close the strategy returns {} (flat) if anything is held, and None
  otherwise.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

BASELINE_DAYS = 90
K = {"BTC-USD": 2.0, "ETH-USD": 1.5, "LTC-USD": 1.5}
POSITION = 1.0 / 3.0
SIGNAL_HOUR = 14


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "I"
    decision_times = ["00:01", "14:00", "close"]
    bar = "60Min"
    fields = ["open", "close"]
    lookback = 24 * 95

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.is_close:
            return {} if ctx.holdings else None
        if ctx.time is None or ctx.time.hour != SIGNAL_HOUR or len(prices) == 0:
            return None

        session = (prices.index - pd.Timedelta(minutes=60)).normalize()
        today = session[-1]
        is_today = session == today
        past_sessions = session[~is_today]

        out: dict[str, float] = {}
        for t in self.universe:
            opens = prices["open"][t]
            closes = prices["close"][t]

            day_open = opens[~is_today].groupby(past_sessions).first()
            day_close = closes[~is_today].groupby(past_sessions).last()
            daily = (day_close / day_open - 1.0).iloc[1:]  # first day may be partial
            daily = daily.replace([float("inf"), float("-inf")], float("nan")).dropna()
            daily = daily.iloc[-BASELINE_DAYS:]

            today_open = opens[is_today].dropna()
            today_close = closes[is_today].dropna()
            if len(daily) < BASELINE_DAYS or today_open.empty or today_close.empty:
                out[t] = 0.0
                continue
            open_px = float(today_open.iloc[0])
            if open_px <= 0.0:
                out[t] = 0.0
                continue

            m = float(daily.mean())
            s = float(daily.std(ddof=1))
            ret = float(today_close.iloc[-1]) / open_px - 1.0
            k = K[t]
            if ret > m + k * s:
                out[t] = POSITION
            elif ret < m - k * s:
                out[t] = -POSITION
            else:
                out[t] = 0.0
        return out

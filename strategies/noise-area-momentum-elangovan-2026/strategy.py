"""Noise-area intraday momentum on SPY and QQQ.

Paper: Elangovan, S. (2026), "Predictable but Not Tradeable: A Pre-Registered
Test of Retail Trading Strategies on US Stocks, Futures and Options,
2016-2026", Zenodo. doi:10.5281/zenodo.25451118

Rules (meta.json "rules"):
1. Trade SPY and QQQ separately with the same noise-area breakout rule, using
   regular-hours 1-minute bars (09:30-16:00 US Eastern). Each ETF has a fixed
   slice of 50% of NAV, so gross exposure is at most 100% (the slice size and
   the absence of volatility-based leverage are our choice).
2. For each ETF and each decision time of day, compute for each of the previous
   14 sessions the absolute move |price at that time / that session's 09:30
   open - 1|. Sigma for that time is the simple average of these 14 values,
   excluding the current session (14-session window from the original
   Zarattini-Aziz-Barbon rule, our choice).
3. Set today's noise area for that time: upper bound = max(today's open,
   previous session's close) x (1 + sigma); lower bound = min(today's open,
   previous session's close) x (1 - sigma) (band construction from the original
   rule, our choice).
4. Compute the session VWAP from 09:30 up to the decision time, as the
   volume-weighted average of each 1-minute bar's (high + low + close) / 3
   (from the original rule, our choice).
5. Decide every half hour from 10:00 to 15:30. The target for an ETF is long
   (+50%) if its price is above both the upper bound and the VWAP, short (-50%)
   if its price is below both the lower bound and the VWAP, and flat otherwise.
   A long is therefore closed once the price falls to the higher of upper bound
   and VWAP, a short once it rises to the lower of lower bound and VWAP, and
   the position can reverse on the same day (decision times and trailing exit
   from the original rule, our choice).
6. One minute before the close, set both ETFs to zero, so no position is held
   overnight (our choice of exit time).

Implementation notes
* The price at a decision time is the close of the last completed 1-minute bar.
  A session's open is the open of its first regular-hours bar. The previous
  close is the last close of the prior session. All prices are the engine's
  adjusted prices. Comparisons are strict.
* A previous session that had closed before the decision time (early close) is
  left out of sigma. If it was trading but the bar at that time is missing, its
  last earlier bar is used. At least 10 of the 14 values are required.
* The ETF's target is flat if there is not enough history or data.
* The first session in the window may be cut off, so it is never counted: 14
  complete prior sessions are needed after it. lookback = 16 full sessions of
  1-minute bars guarantees this.
* If neither ETF's target sign differs from its position sign, nothing is
  traded. If either differs, both target weights are sent.
* On scheduled early-close days (3 July, 24 December, the Friday after
  Thanksgiving) a half-hour decision at or after 13:00 is flat, so that nothing
  is opened after the "close-1" exit.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["SPY", "QQQ"]
SLICE = 0.50
SIGMA_SESSIONS = 14
MIN_SIGMA_VALUES = 10
BARS_PER_SESSION = 390
EARLY_CLOSE_MINUTE = 13 * 60
HALF_HOURS = [
    "10:00", "10:30", "11:00", "11:30", "12:00", "12:30",
    "13:00", "13:30", "14:00", "14:30", "15:00", "15:30",
]


def _is_early_close(date: pd.Timestamp) -> bool:
    """Whether a session on this date is a scheduled 13:00 close."""
    after_thanksgiving = date.month == 11 and date.day_of_week == 4 and 23 <= date.day <= 29
    return after_thanksgiving or (date.month, date.day) in ((7, 3), (12, 24))


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ"]
    rebalance = "I"
    decision_times = HALF_HOURS + ["close-1"]
    bar = "1Min"
    fields = ["open", "high", "low", "close", "volume"]
    lookback = BARS_PER_SESSION * (SIGMA_SESSIONS + 2)

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        flat = {ticker: 0.0 for ticker in TICKERS}
        now = ctx.time
        minute_now = now.hour * 60 + now.minute

        # Any decision that is not on a half hour is the "close-1" exit.
        if now.minute not in (0, 30):
            return flat
        if minute_now >= EARLY_CLOSE_MINUTE and _is_early_close(now):
            return flat

        index = prices.index
        day_of_bar = np.asarray(index.year * 10000 + index.month * 100 + index.day)
        minute_of_bar = np.asarray(index.hour * 60 + index.minute)
        today = now.year * 10000 + now.month * 100 + now.day

        signs = {
            ticker: self._signal(prices, ticker, day_of_bar, minute_of_bar, today, minute_now)
            for ticker in TICKERS
        }
        unchanged = all(
            signs[ticker] == int(np.sign(ctx.holdings.get(ticker, 0.0))) for ticker in TICKERS
        )
        if unchanged:
            return None
        return {ticker: SLICE * signs[ticker] for ticker in TICKERS}

    def _signal(
        self,
        prices: pd.DataFrame,
        ticker: str,
        day_of_bar: np.ndarray,
        minute_of_bar: np.ndarray,
        today: int,
        minute_now: int,
    ) -> int:
        """+1 (long), -1 (short) or 0 (flat) for one ETF at the decision time."""
        data = {name: prices[name][ticker].to_numpy(dtype=float) for name in self.fields}
        valid = np.ones(len(day_of_bar), dtype=bool)
        for values in data.values():
            valid &= np.isfinite(values)
        days = np.unique(day_of_bar)
        # The oldest session may be truncated; then 14 prior sessions and today.
        if len(days) < SIGMA_SESSIONS + 2 or days[-1] != today:
            return 0

        day = day_of_bar[valid]
        minute = minute_of_bar[valid]
        opens = data["open"][valid]
        high = data["high"][valid]
        low = data["low"][valid]
        close = data["close"][valid]
        volume = data["volume"][valid]

        moves = []
        for session in days[-SIGMA_SESSIONS - 1:-1]:
            start = np.searchsorted(day, session, side="left")
            end = np.searchsorted(day, session, side="right")
            if start == end or minute[end - 1] < minute_now:
                continue  # no bars, or the session had already closed
            last = start + np.searchsorted(minute[start:end], minute_now, side="right") - 1
            if last < start:
                continue
            moves.append(abs(close[last] / opens[start] - 1.0))
        if len(moves) < MIN_SIGMA_VALUES:
            return 0
        sigma = float(np.mean(moves))

        today_start = np.searchsorted(day, today, side="left")
        previous_start = np.searchsorted(day, days[-2], side="left")
        if today_start == len(day) or previous_start == today_start:
            return 0  # no bar today, or none in the previous session

        today_open = opens[today_start]
        previous_close = close[today_start - 1]
        upper = max(today_open, previous_close) * (1.0 + sigma)
        lower = min(today_open, previous_close) * (1.0 - sigma)

        traded = volume[today_start:]
        total_volume = traded.sum()
        if total_volume <= 0.0:
            return 0
        typical = (high[today_start:] + low[today_start:] + close[today_start:]) / 3.0
        vwap = (typical * traded).sum() / total_volume

        price = close[-1]
        if price > upper and price > vwap:
            return 1
        if price < lower and price < vwap:
            return -1
        return 0

"""Reversal after the London 4pm currency fix.

Paper: Macharia, D. (2026), "The Merchant's Ledger of the Market: What One
Caravan, Two Machines and Four Million Tests Learned About Price, Crowds and
Time", Zenodo (working paper). doi:10.5281/zenodo.25613656

Rules (meta.json "rules"):
1. Use 1-minute bars in regular US hours. All times are US Eastern.
2. The London 16:00 benchmark time F is 11:00 on most days. It is 12:00 on dates
   from the second Sunday of March up to (not including) the last Sunday of
   March, and from the last Sunday of October up to (not including) the first
   Sunday of November, when US and UK daylight saving time are out of step.
3. The function is called at 11:00, 11:04, 12:00 and 12:04. Only the calls at F
   and F+4 minutes act; the other two calls change nothing.
4. At F, for each of FXE, FXB, FXA and FXY, compute the return from the last
   price available at F-10 minutes to the last price available at F, both on the
   same day.
5. At F, set each ETF's target weight to -25% if its return is positive, +25% if
   negative, and 0 if it is exactly zero or a price from that day is missing.
   Gross exposure is therefore at most 100% of NAV. The order fills one minute
   later.
6. At F+4 minutes, set all four weights to 0. The order fills one minute later,
   about four minutes after entry.
7. Trade every NYSE session on which these times exist, with no threshold on the
   size of the move. No position is held overnight, and the rest of the capital
   stays in cash.

Implementation notes
* Bars are indexed by their end time, so the "last price available at T" is the
  close of the latest same-day bar with an index at or before T that has a price.
  If an ETF did not trade in a minute, its most recent earlier trade of the same
  day is used.
* If there is no trade after F-10 up to F, both prices are the same observation,
  the return is zero and the weight is 0.
* lookback = 200 one-minute bars covers the whole session from the open to 12:00
  (150 minutes); bars from earlier days are filtered out.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["FXE", "FXB", "FXA", "FXY"]
SLICE = 0.25
SIGNAL_MINUTES = 10
HOLD_MINUTES = 4
USUAL_FIX_HOUR = 11
SHIFTED_FIX_HOUR = 12
SUNDAY = 6  # pandas day_of_week: Monday = 0


def _first_sunday(year: int, month: int) -> int:
    """Day of the month of the first Sunday."""
    first = pd.Timestamp(year=year, month=month, day=1)
    return 1 + (SUNDAY - first.day_of_week) % 7


def _last_sunday(year: int, month: int) -> int:
    """Day of the month of the last Sunday (for 31-day months)."""
    last = pd.Timestamp(year=year, month=month, day=31)
    return 31 - (last.day_of_week - SUNDAY) % 7


def _fix_hour(stamp: pd.Timestamp) -> int:
    """US Eastern hour of the London 16:00 benchmark on the date of ``stamp``."""
    year = stamp.year
    day = (stamp.month, stamp.day)
    spring_gap = (3, _first_sunday(year, 3) + 7) <= day < (3, _last_sunday(year, 3))
    autumn_gap = (10, _last_sunday(year, 10)) <= day < (11, _first_sunday(year, 11))
    return SHIFTED_FIX_HOUR if spring_gap or autumn_gap else USUAL_FIX_HOUR


class Strategy(BaseStrategy):
    universe = ["FXE", "FXB", "FXA", "FXY"]
    rebalance = "I"
    decision_times = ["11:00", "11:04", "12:00", "12:04"]
    bar = "1Min"
    fields = ["close"]
    lookback = 200

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        stamp = ctx.time
        if stamp is None:
            return None
        fix_hour = _fix_hour(stamp)
        if stamp.hour != fix_hour:
            return None
        if stamp.minute == HOLD_MINUTES:
            return {t: 0.0 for t in TICKERS}
        if stamp.minute != 0:
            return None

        session = prices.loc[prices.index.normalize() == stamp.normalize()]
        at_fix = session.loc[session.index <= stamp]
        before = session.loc[session.index <= stamp - pd.Timedelta(minutes=SIGNAL_MINUTES)]

        target: dict[str, float] = {}
        for ticker in TICKERS:
            start = before[ticker].dropna()
            end = at_fix[ticker].dropna()
            if start.empty or end.empty:
                target[ticker] = 0.0
                continue
            move = float(end.iloc[-1]) / float(start.iloc[-1]) - 1.0
            if move > 0.0:
                target[ticker] = -SLICE
            elif move < 0.0:
                target[ticker] = SLICE
            else:
                target[ticker] = 0.0
        return target

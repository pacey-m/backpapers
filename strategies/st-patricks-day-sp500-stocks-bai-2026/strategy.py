"""St. Patrick's Day single-stock basket (point-in-time S&P 500 members).

Paper: Bai, M., Qin, Y., Spence, E. and Guo, Z. (2026), "Is There a 'Luck of
the Irish' Sentiment Effect?", Accounting and Finance. doi:10.1111/acfi.70313

Rules (meta.json "rules"):
1. Decision on each session close (daily rebalance). Target date: March 17 of
   each year.
2. To earn the return of the March 17 session (close-to-close), the position
   must be held from the previous session's close. Because trades fill at the
   next session's close, the decision to buy is made on the session before the
   last session on or before March 16... simplified: if the session after the
   current decision date is the first session on or after March 17 (a weekend
   March 17 moves to the next session, assumption), buy.
3. Concretely: on the decision date d, if the next NYSE session is March 17 (or
   the first session after March 17 when it falls on a weekend or holiday), set
   equal weights 1/N on all S&P 500 members on d (N is the number of members),
   total 100% long.
4. Hold through that session. On the following decision date (the target
   session itself), set all weights to 0 (flat).
5. On every other date weights are 0 (cash, no interest). No shorts, no
   leverage.

Implementation notes
* Rules 2 and 3 conflict once the one-session execution lag is applied. We
  follow the stated goal of rule 2 (earn the target session's close-to-close
  return), as the extraction notes instruct. With T = the first session on or
  after March 17:
    - on T-2 (two sessions before T) target 1/N on every member -> fills at the
      close of T-1;
    - on T-1 target flat -> fills at the close of T, so the basket earns
      exactly T's close-to-close return;
    - on every other date target flat (no position).
* Sessions around March 13-19 are found by weekday arithmetic: no NYSE holiday
  falls in that window (Good Friday is never earlier than March 20), so the
  sessions there are exactly the weekdays.
* N is the number of members with a price on the decision date (the columns of
  ``prices`` with a non-NaN last close).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGET_MONTH = 3
TARGET_DAY = 17


def _prev_weekday(day: pd.Timestamp) -> pd.Timestamp:
    day = day - pd.Timedelta(days=1)
    while day.day_of_week >= 5:
        day = day - pd.Timedelta(days=1)
    return day


def _target_session(year: int) -> pd.Timestamp:
    day = pd.Timestamp(year=year, month=TARGET_MONTH, day=TARGET_DAY)
    while day.day_of_week >= 5:
        day = day + pd.Timedelta(days=1)
    return day


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        d = pd.Timestamp(ctx.date).normalize()
        target = _target_session(d.year)
        buy_date = _prev_weekday(_prev_weekday(target))
        if d != buy_date:
            return {}
        last = prices.iloc[-1]
        members = sorted(str(t) for t in last.index[last.notna() & (last > 0)])
        if not members:
            return {}
        w = 1.0 / len(members)
        return {t: float(w) for t in members}

"""Emerging Asia day-of-the-week long-short (long Wed/Fri, short Mon).

Paper: Aslam, F., Memon, B. A. and Mughal, K. S. (2020), "Risk-adjusted and
Bonferroni-adjusted seasonality in emerging Asian stock markets", Economic
Journal of Emerging Markets 12(1), 80-92. doi:10.20885/ejem.vol12.iss1.art7

Rules (meta.json "rules"):
1. Universe: EWY, EWT, INDA, THD, EIDO, EPHE, EWM, equal weight within the basket.
2. Each ETF's daily return is the close-to-close return of a US session. The
   target weekday of a return is the weekday of the session whose close ends
   that return.
3. Long days: Wednesday and Friday returns. Short day: Monday returns. No
   position on Tuesday and Thursday returns.
4. Basket gross exposure is 1.0 NAV while a position is on: each ETF gets +1/7
   on long days and -1/7 on short days, and 0 on flat days.
5. Because trades fill at the next session's close, the weights set on decision
   date d must be those that earn the return of the target day. Set the weights
   on d from the weekday of the session after next (the target day, d+2
   sessions), so that a position entered at the close of d+1 earns the target
   day's return (d+1 close to d+2 close). Consecutive same-sign days do not need
   to be re-traded.
6. After a holiday, use the actual weekday of the target session. If a target
   session falls on a holiday-shifted week, apply the weekday of its calendar
   date.
7. Rebalance daily. Uninvested capital stays in cash with no interest.

Implementation notes
* ``prices`` never contains future dates, so the target session is found with
  a weekday cycle: d + 2 business days (Mon->Wed, Tue->Thu, Wed->Fri,
  Thu->next Mon, Fri->next Tue). Exchange holidays are not modelled in this
  forward step (simplest reading, as in the extraction notes); around a holiday
  the target weekday may therefore be off by one session.
* If the current holdings already have the target sign on every ETF (or the
  target is flat and nothing is held), the strategy returns ``None`` so that
  consecutive same-sign days are not re-traded.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["EWY", "EWT", "INDA", "THD", "EIDO", "EPHE", "EWM"]
LONG_DAYS = {2, 4}   # Wednesday, Friday
SHORT_DAYS = {0}     # Monday
TARGET_OFFSET = 2    # target session = decision date + 2 sessions


class Strategy(BaseStrategy):
    universe = list(TICKERS)
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = pd.Timestamp(ctx.date).normalize() + pd.offsets.BDay(TARGET_OFFSET)
        dow = target.day_of_week
        if dow in LONG_DAYS:
            sign = 1
        elif dow in SHORT_DAYS:
            sign = -1
        else:
            sign = 0

        held = {t: w for t, w in ctx.holdings.items() if w != 0.0}
        if sign == 0:
            if not held:
                return None
        elif set(held) == set(TICKERS) and all(
            (w > 0) == (sign > 0) for w in held.values()
        ):
            return None

        w = float(sign) / len(TICKERS)
        return {t: w for t in TICKERS}

"""Buying Indian equities at monthly derivatives expiry.

Paper: Kushala, A. V. L. (2026), "A Study on Rupee Cost Averaging Through
Flexible SIPs", Zenodo. doi:10.5281/zenodo.18546366

Rules (meta.json "rules"):
1. Monthly expiry date E: the last Thursday of the calendar month for months up
   to and including August 2025, and the last Tuesday of the month from
   September 2025 onward. No adjustment is made for exchange holidays.
2. Each session, take the decision date d and let n be the next Monday-to-Friday
   day after d.
3. Entry: if an expiry date E satisfies d < E <= n, set the INDA target weight
   to 1.0. The trade fills at the next session's close, which is normally the
   close of E.
4. Holding: otherwise take E as the most recent expiry date on or before d (it
   may fall in the previous month) and count k, the number of sessions in the
   price history dated after E and up to and including d. If k is 3 or less, set
   the INDA weight to 1.0.
5. Exit: in all other cases (k of 4 or more) set the INDA weight to 0. With
   normal calendars the position is therefore held from the close of E to the
   close of the fifth session after E.
6. The rest of the capital is uninvested cash. No leverage and no short
   positions. The strategy is expected to be out of the market about three
   quarters of the time.

Implementation notes
* The rule is stateless: the target comes from the dates alone on every session.
* Expiry dates are built for the previous, current and next month, so the entry
  test works across month ends. The month of E decides Thursday or Tuesday.
* The rules are applied literally around NYSE holidays. If E itself is not a
  NYSE session, an entry signalled the session before fills at the following
  close. If n is a holiday that falls before E, the entry test does not fire and
  the position is opened by the holding rule on the first decision on or after E.
* lookback = 40 sessions, which always reaches back past the most recent expiry.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

THURSDAY = 3
TUESDAY = 1
FIRST_TUESDAY_MONTH = pd.Period("2025-09", freq="M")
MAX_SESSIONS_AFTER = 3


def expiry_date(month: pd.Period) -> pd.Timestamp:
    """Last Thursday (up to August 2025) or last Tuesday (later) of ``month``."""
    weekday = TUESDAY if month >= FIRST_TUESDAY_MONTH else THURSDAY
    last_day = month.to_timestamp(how="end").normalize()
    return last_day - pd.Timedelta(days=(last_day.day_of_week - weekday) % 7)


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "D"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        d = ctx.date.normalize()
        n = d + pd.offsets.BDay(1)
        month = d.to_period("M")
        expiries = [expiry_date(month + shift) for shift in (-1, 0, 1)]

        # Entry: an expiry falls after d and no later than the next weekday.
        if any(d < e <= n for e in expiries):
            return {"INDA": 1.0}

        # Holding and exit: count sessions since the most recent expiry.
        last_expiry = max(e for e in expiries if e <= d)
        k = int((prices.index > last_expiry).sum())
        return {"INDA": 1.0 if k <= MAX_SESSIONS_AFTER else 0.0}

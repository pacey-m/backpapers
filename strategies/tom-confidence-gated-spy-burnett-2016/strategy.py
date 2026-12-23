"""Confidence-gated turn-of-the-month in SPY.

Paper: Burnett, J. E. (2016), "Liquidity and investor confidence in the
turn-of-the-month regularity", Applied Economics Letters.
doi:10.1080/13504851.2016.1184218

Rules (meta.json "rules"):
1. Instruments: trade SPY only. ^VIX is a signal and always has weight 0.
2. Decide every session (rebalance D).
3. Turn-of-month window: the last session of a calendar month and the first 3
   sessions of the next month. The last session of a month is a date whose
   next weekday falls in a different month. The first 3 sessions are the 3
   earliest dates in the data of the current calendar month.
4. Confidence proxy: confidence is high if the ^VIX close on the decision date
   is below the median of the last 250 sessions of ^VIX closes (including the
   decision date). Otherwise confidence is low.
5. If the date is inside the turn-of-month window AND confidence is high, set
   SPY weight to 1.0. Otherwise set SPY weight to 0 (cash, no interest).
6. No shorting and no leverage. The strategy is expected to be invested about
   10-15% of sessions, so it is out of the market roughly 85-90% of the time.

Implementation notes
* "Last session of the month" follows rule 3 literally: the next weekday after
  the decision date (Friday -> Monday) is in a different month. A holiday on
  the true last weekday can therefore shift the window by a day (as noted in
  meta.replication.deviations); ctx.is_month_end is deliberately not used.
* "First 3 sessions" counts the rows of ``prices`` that fall in the decision
  date's calendar month, up to and including the decision date; the date is in
  the window if it is the 1st, 2nd or 3rd of them. lookback = 260 always
  covers the whole current month.
* "Below the median" is a strict comparison. A missing (NaN) VIX close or
  fewer than 250 VIX closes is treated as low confidence (cash).
* Weights are targets on the decision date; the engine fills them at the next
  session's close (engine convention, not shifted here).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "SPY"
SIGNAL = "^VIX"
MEDIAN_WINDOW = 250
FIRST_SESSIONS = 3
WEIGHT_IN = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        date = pd.Timestamp(prices.index[-1])

        # Last session of the month: next weekday falls in a different month.
        step = 3 if date.day_of_week == 4 else (2 if date.day_of_week == 5 else 1)
        next_weekday = date + pd.Timedelta(days=step)
        is_last = next_weekday.month != date.month

        # First 3 sessions: position of the date among this month's rows.
        idx = prices.index
        in_month = (idx.year == date.year) & (idx.month == date.month)
        is_first = int(in_month.sum()) <= FIRST_SESSIONS

        in_window = is_last or is_first

        # Confidence: VIX close below the median of the last 250 closes.
        vix = prices[SIGNAL].iloc[-MEDIAN_WINDOW:]
        vix_now = vix.iloc[-1]
        confident = False
        if len(vix) >= MEDIAN_WINDOW and pd.notna(vix_now) and vix.notna().all():
            confident = float(vix_now) < float(vix.median())

        spy = WEIGHT_IN if (in_window and confident) else 0.0
        return {TRADED: float(spy), SIGNAL: 0.0}

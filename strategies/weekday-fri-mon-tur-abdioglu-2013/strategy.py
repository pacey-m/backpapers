"""Turkish day-of-the-week effect: long Friday, short Monday (TUR ETF).

Paper: Abdioglu, Z. and Degirmenci, N. (2013), "Seasonal Anomalies in Istanbul
Stock Exchange", Business and Economics Research Journal.
https://econpapers.repec.org/RePEc:ris:buecrj:0126

Rules (meta.json "rules"):
1. Instrument: TUR only, with daily adjusted closes.
2. The rule is defined by the close-to-close return earned on each weekday.
   Friday's return (Thursday close to Friday close) is earned long, with a
   weight of +1.0.
3. Monday's return (Friday close to Monday close) is earned short, with a
   weight of -1.0.
4. Tuesday, Wednesday and Thursday returns are not held (weight 0).
5. The strategy is therefore long TUR from the Thursday close to the Friday
   close, short TUR from the Friday close to the Monday close, and flat from
   the Monday close to the Thursday close. The engine's next-close execution
   lag must be handled so that these holding windows are matched as closely
   as possible. Decide each position on the session before the one whose
   close starts the holding window.
6. If a Monday or Friday is a US market holiday, use the next or previous
   available session in the same way, skipping the missing day.
7. Rebalance daily. The strategy is in the market about 40% of the time
   (Friday and Monday returns only).
8. No leverage beyond 1.0 gross.

Implementation notes
* A weight returned on decision date t trades at the close of the next
  session, so the decision is made one session before the close that starts
  each holding window:
    - Wednesday decision -> +1.0 (filled at Thursday's close, earns Friday);
    - Thursday decision  -> -1.0 (filled at Friday's close, earns Monday);
    - Friday, Monday and Tuesday decisions -> 0.0 (flat from Monday's close
      until Thursday's close).
* The weekday is read from the decision date. The strategy only sees past
  prices and the decision date's calendar flags, not the future session
  calendar, so it cannot tell ahead of time that a later session in the week
  is a holiday. Rule 6 is therefore applied in its simplest form: the weekday
  mapping above is kept as it is. In a week with a holiday (for example Good
  Friday or Thanksgiving), the fills land on the next available session, which
  shifts that week's holding windows by one session. This is a known
  approximation.
* Returning 0.0 while already flat trades nothing and costs nothing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "TUR"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0
WEDNESDAY = 2  # decision day for the long Friday position
THURSDAY = 3   # decision day for the short Monday position


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekday = int(ctx.date.day_of_week)
        if weekday == WEDNESDAY:
            return {TICKER: LONG_WEIGHT}
        if weekday == THURSDAY:
            return {TICKER: SHORT_WEIGHT}
        return {TICKER: 0.0}

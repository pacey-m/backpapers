"""Wednesday effect in Indian equities (INDA).

Paper: Kumar, H. and Jawa, R. (2017), "Efficient Market Hypothesis and Calendar
Effects: Empirical Evidences from the Indian Stock Markets", SSRN Electronic
Journal, SSRN 2981633.

Rules (meta.json "rules"):
1. Decision at each session close (daily rebalance). The target weight in INDA
   is +1.0 when the next trading session is a Tuesday or a Wednesday, so that
   the position is held from the Tuesday close to the Wednesday close.
2. Because trades fill at the next session's close, the weight is +1.0 on the
   decision at the close of Monday (fills Tuesday close) and on the decision at
   the close of Tuesday (keeps the position through Wednesday). The weight is 0
   on the decisions at the close of Wednesday, Thursday and Friday.
3. Use the weekday of the decision date. If Monday is a holiday, the position
   is entered on the first decision of the week that precedes a Wednesday
   session. If Tuesday or Wednesday is a holiday, simply use the actual
   calendar weekday of the decision date as described.
4. The rest of the capital stays in cash, which earns nothing. No shorting and
   no leverage.

Implementation notes
* Rules 2 and 3 say to use the decision date's weekday, so the target is 1.0
  when ctx.date is a Monday or Tuesday and 0 otherwise. Where rule 1's "next
  session" wording would differ (e.g. a Friday decision before a Monday
  holiday), the decision-date weekday of rules 2-3 is followed. With a Monday
  holiday, the Tuesday decision is the first of the week and enters the
  position (it precedes the Wednesday session), consistent with rule 3.
* To avoid re-trading the drifted position, a Monday/Tuesday decision keeps an
  existing INDA position as it is (None) and only buys 1.0 when flat.
* Only the calendar is used; prices are not needed beyond a minimal window.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
WEIGHT = 1.0
HOLD_DAYS = (0, 1)  # Monday, Tuesday (decision-date weekday)


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if int(ctx.date.day_of_week) in HOLD_DAYS:
            return {TICKER: None} if held else {TICKER: WEIGHT}
        return {TICKER: 0.0}

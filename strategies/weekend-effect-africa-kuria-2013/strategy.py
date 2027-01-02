"""Monday-to-Thursday day-of-the-week trade on African equities (AFK).

Paper: Kuria, A. M. and Riro, G. K. (2013), "Stock Market Anomalies: A Study of
Seasonal Effects on Average Returns of Nairobi Securities Exchange", Research
Journal of Finance and Accounting 4(7), 207-214.
https://datakata.files.wordpress.com/2015/09/allan-muchemi-kuria-dan-dr-george-kamau-riro-2013.pdf

Rules (meta.json "rules"):
1. Trade one instrument, AFK, long only: the target weight is either 100% of NAV
   (our choice of size) or 0%, with no short position and no other filter. The
   decision is made at every daily close and fills at the next session's close.
2. Entry, to buy at Monday's close: when the decision date is a Friday, set the
   AFK weight to 100%.
3. Holding period: when the decision date is a Monday or a Tuesday, keep the AFK
   weight at 100%, so the position earns the Tuesday, Wednesday and Thursday
   returns.
4. Exit, to sell at Thursday's close: when the decision date is a Wednesday or a
   Thursday, set the AFK weight to 0% and stay in cash until the next entry. The
   strategy is expected to be out of the market about 40% of the time (from
   Thursday's close to Monday's close).

Implementation notes
* The weekday is that of the decision date. The one-session execution lag is
  already built into the rules, so the weekdays are not shifted again.
* There is no holiday calendar: a holiday can move the entry to Tuesday or the
  exit to Friday.
* "Keep at 100%" returns a 100% target rather than None, so that a position is
  still opened on a Monday or Tuesday when there was no Friday decision that week.
* The signal uses no price history, so lookback is a single session.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "AFK"
INVESTED_WEIGHT = 1.0
# pandas day_of_week: Monday = 0, ..., Friday = 4.
INVESTED_DAYS = (4, 0, 1)  # Friday, Monday, Tuesday decisions


class Strategy(BaseStrategy):
    universe = ["AFK"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        invested = ctx.date.day_of_week in INVESTED_DAYS
        return {TICKER: INVESTED_WEIGHT if invested else 0.0}

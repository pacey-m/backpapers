"""January size effect: long micro caps, short large caps, in January only.

Paper: Keim, D. B. (1983), "Size-related anomalies and stock return
seasonality", Journal of Financial Economics 12(1), 13-32.
doi:10.1016/0304-405x(83)90025-9

Rules (meta.json "rules"):
1. Instruments are IWC (small-firm leg) and SPY (large-firm leg). The strategy
   is evaluated daily.
2. For a given year and month, the month's last session is taken to be its last
   weekday (Monday to Friday), and its penultimate session is the weekday before
   that one. This is computed from the calendar alone, without using future
   prices.
3. The holding window on a decision date is true if the date is in December and
   on or after December's penultimate session, or if the date is in January and
   strictly before January's penultimate session. It is false on all other
   dates.
4. If the holding window is true and no position is held, set the target weights
   to IWC +1.0 and SPY -1.0. In a normal year this is decided on December's
   penultimate session and filled at the close of December's last session, so
   the position earns returns from the first session of January.
5. If the holding window is false and a position is held, set both weights to 0.
   In a normal year this is decided on January's penultimate session and filled
   at the close of January's last session.
6. On every other date make no change: the position is not rebalanced while it
   is open.
7. Outside the window the portfolio is entirely in cash, which is about 11
   months of each year.

Implementation notes
* The last weekday of a month comes from the business-month-end offset (no
  exchange holiday calendar), and the penultimate one is one business day
  earlier.
* "A position is held" means ctx.holdings is not empty (either leg counts).
* A backtest that begins inside the window enters on the first decision date.
* Prices are not used: the signal depends on the decision date alone.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMALL = "IWC"
LARGE = "SPY"
LEG_WEIGHT = 1.0


def _penultimate_weekday(date: pd.Timestamp) -> pd.Timestamp:
    """The weekday before the last weekday of ``date``'s month."""
    last = date + pd.offsets.BusinessMonthEnd(0)
    return last - pd.offsets.BDay(1)


def _in_window(date: pd.Timestamp) -> bool:
    day = date.normalize()
    if day.month == 12:
        return bool(day >= _penultimate_weekday(day))
    if day.month == 1:
        return bool(day < _penultimate_weekday(day))
    return False


class Strategy(BaseStrategy):
    universe = ["IWC", "SPY"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        window = _in_window(ctx.date)
        held = bool(ctx.holdings)
        if window and not held:
            return {SMALL: LEG_WEIGHT, LARGE: -LEG_WEIGHT}
        if not window and held:
            return {SMALL: 0.0, LARGE: 0.0}
        return None

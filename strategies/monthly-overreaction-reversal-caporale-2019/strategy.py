"""Monthly overreaction fade on Dow, gold, oil and currency futures.

Paper: Caporale, G. M., Gil-Alana, L. A. and Plastun, A. (2019), "Long-term price
overreactions: are markets inefficient?", Journal of Economics and Finance 43,
657-680. doi:10.1007/s12197-018-9464-8

Rules (meta.json "rules"):
1. Markets: the nine futures YM=F, GC=F, CL=F, 6E=F, 6J=F, 6B=F, 6A=F, 6C=F and
   6S=F, each treated independently with the same rule. Decisions are made on the
   last session of each month.
2. For each market and each calendar month, compute the month's range as (highest
   daily close in the month minus lowest daily close in the month) divided by the
   lowest daily close in the month.
3. The month just ended is an overreaction if its range is strictly greater than
   the mean plus 1 standard deviation (dividing by n) of the ranges of the 30
   months before it (the current month is excluded from these 30, our choice).
4. If the month was an overreaction, take the opposite side for the next month:
   go short if the month-end close is above the previous month-end close, and
   long if it is below (no position if unchanged). The direction measured from
   month-end to month-end is our choice.
5. Hold the position until the next month-end, when it is closed unless that
   month again gives a signal, which then sets the new position. No profit target
   or stop-loss is applied.
6. Each market has a fixed slice of one ninth of NAV (our choice): weight -1/9
   when short, +1/9 when long and 0 without a signal. Unused slices stay
   uninvested, and most markets are expected to be flat in most months.

Implementation notes
* Each market's closes are grouped by calendar month after dropping NaNs. The
  first month in the window may be partial, so it is never used. A market with
  fewer than 30 complete months before the current one gets weight 0.
* A month whose lowest close is zero or negative has a missing range. There is no
  signal if the current month's range is missing, or if fewer than 24 of the 30
  reference ranges are valid.
* Prices are back-adjusted, so the range is a ratio and the direction is a
  comparison of two closes of the same series.
* The engine's one forced initial decision, two sessions before OOS_START, is not
  a month-end; there the month to date stands in for the month just ended.
* lookback = 700 sessions (about 33 months) covers the partial first month, the
  30 reference months and the current month.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

REFERENCE_MONTHS = 30
MIN_VALID_RANGES = 24
STD_MULTIPLE = 1.0
SLICE = 1.0 / 9.0


class Strategy(BaseStrategy):
    universe = ["YM=F", "GC=F", "CL=F", "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {t: self._position(prices[t].dropna()) for t in self.universe}

    def _position(self, closes: pd.Series) -> float:
        """Weight of one market: fade the latest month if its range was abnormal."""
        if closes.empty:
            return 0.0
        by_month = closes.groupby(closes.index.to_period("M"))
        # Drop the first month of the window, which may be partial.
        high = by_month.max().iloc[1:]
        low = by_month.min().iloc[1:]
        month_end = by_month.last().iloc[1:]
        if len(month_end) < REFERENCE_MONTHS + 1:
            return 0.0

        positive_low = low.where(low > 0.0)
        ranges = (high - positive_low) / positive_low
        current = ranges.iloc[-1]
        reference = ranges.iloc[-(REFERENCE_MONTHS + 1):-1].dropna()
        if pd.isna(current) or len(reference) < MIN_VALID_RANGES:
            return 0.0

        threshold = reference.mean() + STD_MULTIPLE * reference.std(ddof=0)
        if not current > threshold:
            return 0.0

        close = month_end.iloc[-1]
        previous = month_end.iloc[-2]
        if close > previous:
            return -SLICE
        if close < previous:
            return SLICE
        return 0.0

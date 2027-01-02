"""Bitcoin power law annual mean reversion.

Paper: Şenel, K. and Yilmaz, F. (2026), "Bitcoin valuation through power law
analysis: Evidence for long-term mean reversion and short-term momentum",
Journal of Business, Economics and Finance 15(1), 65-77.
doi:10.17261/pressacademia.2026.2034

The paper only measures returns by valuation decile. The trading rule is ours.

Rules (meta.json "rules"):
1. Trade only BTC-USD and make a decision at every daily close (every calendar
   day). Use only closes up to and including the decision day, taking all the
   history available (expanding window).
2. For each day s in the history, regress log10 of the close on log10 of the
   number of calendar days since 3 January 2009, using ordinary least squares on
   all available days from the first one through s (at least 10 observations).
   The fair value of day s is 10 to the power of the fitted value at s. A past
   day's estimate is never revised with later data.
3. The deviation of day s is its close divided by its fair value, minus 1.
4. The decile of day s is found by taking the share of all deviations from the
   first estimate through day s (day s included) that are less than or equal to
   the deviation of day s, and computing ceil(10 x share), limited to 1..10.
   Decile 1 is the most undervalued and decile 10 the most overvalued. No decile
   is assigned until at least 365 deviations exist (our choice).
5. The signal of day s is +1 (long) if its decile is 1 or 5 (our choice of which
   deciles to buy, based on the paper's annual results).
6. The signal of day s is -1 (short) if its decile is 9 or 10, the two deciles
   the paper finds weakest over one year, although their mean returns are still
   positive (our choice to short them). It is 0 for every other decile and for
   days without a decile.
7. Each day's signal is a slice of 1/365 of NAV held for 365 days. The target
   weight in BTC-USD is the sum of the signals of the last 365 days (decision day
   included) divided by 365, so it lies between -1 and +1. Rebalance to this
   weight every day and leave the rest in cash (our choice of overlapping equal
   slices).

Implementation notes
* expanding = True: ``prices`` holds every close since the history begins.
  Missing or non-positive closes are dropped before fitting.
* The expanding regressions use cumulative sums, so the estimate of day s only
  uses data through s. x and y are measured from their first values to avoid
  numerical cancellation (this does not change the fit).
* The signals of the previous 364 days are recomputed from the history at each
  decision; no state is kept. The sum is always divided by 365.
* The decile is computed in integer arithmetic, so ceil is exact.
* lookback = 738 days: 374 closes give the first decile (the 365th deviation),
  and 364 more give a full set of 365 slices at the first decision.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
GENESIS = pd.Timestamp("2009-01-03")
MIN_OBS = 10
MIN_DEVIATIONS = 365
SLICE_DAYS = 365
LONG_DECILES = (1, 5)
SHORT_DECILES = (9, 10)


def _deviations(close: pd.Series) -> np.ndarray:
    """Close / expanding power law fair value - 1, from the MIN_OBS-th close on."""
    days = (close.index - GENESIS).days.to_numpy(dtype=float)
    x = np.log10(days)
    y = np.log10(close.to_numpy(dtype=float))
    x = x - x[0]
    y = y - y[0]

    n = np.arange(1, len(x) + 1, dtype=float)
    sum_x = np.cumsum(x)
    sum_y = np.cumsum(y)
    sum_xx = np.cumsum(x * x)
    sum_xy = np.cumsum(x * y)

    first = MIN_OBS - 1
    n, sum_x, sum_y = n[first:], sum_x[first:], sum_y[first:]
    slope = (sum_xy[first:] - sum_x * sum_y / n) / (sum_xx[first:] - sum_x * sum_x / n)
    intercept = (sum_y - slope * sum_x) / n
    fitted = intercept + slope * x[first:]
    return 10.0 ** (y[first:] - fitted) - 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = (MIN_OBS - 1) + MIN_DEVIATIONS + (SLICE_DAYS - 1)
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        close = close[close > 0.0]
        if len(close) < MIN_OBS - 1 + MIN_DEVIATIONS:
            return {TICKER: 0.0}

        deviation = _deviations(close)
        dates = close.index[MIN_OBS - 1:]

        # Only days with a decile that fall within the last SLICE_DAYS calendar days.
        window_start = ctx.date - pd.Timedelta(days=SLICE_DAYS - 1)
        start = max(int(dates.searchsorted(window_start)), MIN_DEVIATIONS - 1)

        total = 0
        for i in range(start, len(deviation)):
            count = i + 1
            at_or_below = int(np.count_nonzero(deviation[:count] <= deviation[i]))
            decile = min(max((10 * at_or_below + count - 1) // count, 1), 10)
            if decile in LONG_DECILES:
                total += 1
            elif decile in SHORT_DECILES:
                total -= 1

        return {TICKER: total / SLICE_DAYS}

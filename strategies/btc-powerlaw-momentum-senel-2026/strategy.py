"""Bitcoin power law overvaluation momentum.

Paper: Şenel, K. and Yilmaz, F. (2026), "Bitcoin valuation through power law
analysis: Evidence for long-term mean reversion and short-term momentum",
Journal of Business, Economics and Finance 15(1), 65-77.
doi:10.17261/pressacademia.2026.2034

Rules (meta.json "rules"):
1. Trade only BTC-USD on the crypto calendar and decide once a day, on each UTC
   daily close.
2. For every day s, fit an ordinary least squares line of log10(close) on
   log10(number of calendar days from 3 January 2009 to that day), using all
   daily closes available from the start of the data up to and including s
   (expanding window). The fair value of day s is 10 raised to the fitted value
   at s.
3. A fit, and so a deviation, exists only once at least 10 daily closes are
   available.
4. The deviation of day s is close(s) divided by fair value(s), minus 1. Each
   past day keeps the deviation obtained from the fit made with data up to that
   day only.
5. Day s is in the top decile (decile 10) if the share of all deviations from
   the first one through day s that are less than or equal to the deviation of
   day s is greater than 0.9 (ranking against past and present values only is
   our choice).
6. A top-decile day is a buy signal for Bitcoin, the state in which the paper
   finds the highest weekly returns. Days in any other decile give no signal,
   and no short position is ever taken (our choice). The rule is expected to be
   in cash most of the time, very roughly nine days in ten.
7. Each signal is held for 7 days, the paper's weekly horizon, as one of seven
   overlapping slices (our choice): on each decision day t the target weight is
   the number of top-decile days among days t-6 to t, divided by 7. The rest of
   the capital stays in cash.

Implementation notes
* `expanding = True`: `prices` holds every close since the data begins, so the
  fits and the deviation history are recomputed from it on each call (no state).
* The expanding regressions use cumulative sums. x and y are measured from their
  first values, which leaves the residuals unchanged and limits rounding error.
* Days with a missing close are dropped. They have no fit and no signal.
* The target weight is sent every day, so a held position is brought back to
  k/7 after price drift.
* lookback = 16 closes: 10 for the first fit plus 6 more days of signals.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
GENESIS = pd.Timestamp("2009-01-03")
MIN_CLOSES = 10
TOP_SHARE = 0.9
HOLD_DAYS = 7


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = MIN_CLOSES + HOLD_DAYS - 1
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER]
        close = close[close > 0.0]
        if len(close) < MIN_CLOSES:
            return {TICKER: 0.0}

        x = np.log10((close.index - GENESIS).days.to_numpy(dtype=float))
        y = np.log10(close.to_numpy(dtype=float))
        x = x - x[0]
        y = y - y[0]

        # Expanding OLS of y on x: element s uses observations up to and including s.
        n = np.arange(1, len(x) + 1, dtype=float)
        sum_x = np.cumsum(x)
        sum_y = np.cumsum(y)
        sum_xx = np.cumsum(x * x)
        sum_xy = np.cumsum(x * y)

        first = MIN_CLOSES - 1
        n, sum_x, sum_y = n[first:], sum_x[first:], sum_y[first:]
        sum_xx, sum_xy = sum_xx[first:], sum_xy[first:]
        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_xx - sum_x * sum_x)
        intercept = (sum_y - slope * sum_x) / n
        deviation = 10.0 ** (y[first:] - intercept - slope * x[first:]) - 1.0
        dates = close.index[first:]

        # Top-decile days among days t-6 to t, each ranked against its own past.
        start = ctx.date - pd.Timedelta(days=HOLD_DAYS - 1)
        signals = 0
        for i in range(max(len(deviation) - HOLD_DAYS, 0), len(deviation)):
            if dates[i] < start:
                continue
            share = np.count_nonzero(deviation[: i + 1] <= deviation[i]) / (i + 1)
            if share > TOP_SHARE:
                signals += 1

        return {TICKER: signals / HOLD_DAYS}

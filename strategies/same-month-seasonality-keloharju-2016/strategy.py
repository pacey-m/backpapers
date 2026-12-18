"""Same-calendar-month stock return seasonality (long-short).

Paper: Keloharju, M., Linnainmaa, J. T. and Nyberg, P. (2016), "Return
Seasonalities", The Journal of Finance. doi:10.1111/jofi.12398

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time).
2. Decide at the last session of each month. The target month is the next
   calendar month, m.
3. For each stock, compute its total return in each of the past calendar months
   equal to m (same month in earlier years) from month-end adjusted closes,
   using the available history (the window is about 500 sessions, so at most
   1 or 2 past observations are available).
4. Signal = average of those past same-month returns. Require at least 1
   observation, and exclude stocks with missing data.
5. Rank stocks by the signal. Go long the top decile and short the bottom
   decile, equal weighted, with +0.5 total long weight and -0.5 total short
   weight (gross 1.0).
6. Hold for the month and recompute at the next month-end. Cash is uninvested.

Implementation notes
* Month-end closes are the close on the last session of each calendar month in
  the window. The return for month k is close(end of k) / close(end of k-1) - 1;
  an observation is skipped when either close is missing (NaN) or not positive,
  or when month k-1 is not in the window.
* The target month m is the calendar month after the decision date's month.
  The engine's forced first decision is not a month-end; there m is still the
  month after the decision date's month, and the partial current month is never
  used as a same-month observation (only months before the current one count).
* If fewer than 20 stocks have a signal, hold nothing (extraction notes).
* Decile size = floor(N / 10) stocks per leg (at least 1). Ties are broken
  deterministically by ticker.
* lookback = 500 sessions (the index universe's maximum), giving 1-2 past
  observations of each calendar month.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TOTAL = 0.5
SHORT_TOTAL = 0.5
MIN_STOCKS = 20
DECILE = 10


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        periods = prices.index.to_period("M")
        is_last = np.append(periods[1:] != periods[:-1], True)
        month_end = prices[is_last]
        month_end = month_end.where(month_end > 0)
        me_periods = month_end.index.to_period("M")

        prev = month_end.shift(1)
        rets = month_end / prev - 1.0
        # A return needs the previous row to be the immediately preceding month.
        consecutive = np.append(False, (me_periods[1:] - me_periods[:-1]) == 1) \
            if len(me_periods) > 1 else np.array([False] * len(me_periods))
        # Normalise the period difference check to booleans.
        consecutive = np.array(
            [False] + [int((me_periods[i] - me_periods[i - 1]).n) == 1
                       for i in range(1, len(me_periods))]
        )

        current = pd.Timestamp(ctx.date).to_period("M")
        target_month = (current + 1).month
        rows = consecutive & (me_periods.month == target_month) & (me_periods < current)
        past = rets[rows]
        if past.empty:
            return {}

        past = past.replace([np.inf, -np.inf], np.nan)
        signal = past.mean(axis=0, skipna=True)
        counts = past.notna().sum(axis=0)
        signal = signal[(counts >= 1) & np.isfinite(signal)]
        if len(signal) < MIN_STOCKS:
            return {}

        ranked = sorted(((float(v), str(t)) for t, v in signal.items()),
                        key=lambda x: (x[0], x[1]))
        n = max(len(ranked) // DECILE, 1)
        shorts = [t for _, t in ranked[:n]]
        longs = [t for _, t in ranked[-n:]]

        out: dict[str, float] = {}
        for t in longs:
            out[t] = LONG_TOTAL / n
        for t in shorts:
            out[t] = -SHORT_TOTAL / n
        return out

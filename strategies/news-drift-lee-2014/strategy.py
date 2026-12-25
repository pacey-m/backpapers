"""Drift after large news-like moves in high-uncertainty stocks.

Paper: Lee, E., Strong, N. C. and Zhu, Z. (2014), "Did Regulation Fair
Disclosure, SOX, and Other Analyst Regulations Reduce Security Mispricing?",
Journal of Accounting Research. doi:10.1111/1475-679x.12051

Rules (meta.json "rules"):
1. Rebalance at the last session of each month, using only adjusted daily closes
   up to and including that day, for the S&P 500 members on that date.
2. For each session, compute every member's simple daily return and subtract the
   equal-weighted average return of all members with a valid return that
   session; the result is the stock's abnormal return.
3. The event window is the last 21 sessions, including the decision date. The
   estimation window is the 252 sessions immediately before the event window.
4. For each stock, compute the standard deviation of its abnormal returns over
   the estimation window. Require at least 200 valid observations there and a
   valid close on the decision date; other stocks are ignored.
5. Proxy for high information uncertainty: rank the eligible stocks by that
   standard deviation and keep only the top third (the most volatile).
6. For each stock kept, take the session in the event window with the largest
   absolute abnormal return. It counts as a news event if that absolute value is
   at least 3 times the stock's estimation-window standard deviation.
7. Buy the stocks whose event-day abnormal return is positive and short those
   whose event-day abnormal return is negative. Stocks without an event get zero
   weight.
8. Each long position has weight 0.5 / max(number of longs, 10), and each short
   position has weight -0.5 / max(number of shorts, 10). Each side is therefore
   at most 50% of NAV and no name exceeds 5%; a side with fewer than 10 names is
   left partly in cash.
9. Hold the positions until the next month-end, then rebuild the portfolio from
   scratch.

Implementation notes
* Returns are price / previous price - 1 with no forward filling, so a missing
  close makes both adjacent returns missing.
* The cross-sectional mean uses the members passed on the decision date.
* lookback = 274 closes, giving 252 + 21 = 273 daily returns. With fewer rows,
  all weights are zero.
* The standard deviation is the sample one (ddof=1). A zero or NaN value makes
  the stock ineligible.
* The top third is floor(n / 3) stocks; equal standard deviations are ordered by
  ticker.
* If two event-window days tie for the largest absolute abnormal return, the
  most recent one is used.
* The engine's forced first decision is not a month-end; the same rules apply.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

EVENT_WINDOW = 21
ESTIMATION_WINDOW = 252
MIN_OBSERVATIONS = 200
EVENT_THRESHOLD = 3.0
SIDE_GROSS = 0.5
MIN_NAMES_PER_SIDE = 10
ROWS_NEEDED = ESTIMATION_WINDOW + EVENT_WINDOW + 1


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = ROWS_NEEDED

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < ROWS_NEEDED:
            return {}

        returns = (prices / prices.shift(1) - 1.0).iloc[1:]
        abnormal = returns.sub(returns.mean(axis=1), axis=0)
        event = abnormal.iloc[-EVENT_WINDOW:]
        estimation = abnormal.iloc[-(EVENT_WINDOW + ESTIMATION_WINDOW):-EVENT_WINDOW]

        sigma = estimation.std(ddof=1)
        eligible = (
            (estimation.count() >= MIN_OBSERVATIONS)
            & prices.iloc[-1].notna()
            & (sigma > 0.0)
        )
        ranked = sigma[eligible].sort_index().sort_values(ascending=False, kind="stable")
        volatile = ranked.iloc[: len(ranked) // 3]

        # Newest day first, so argmax picks the most recent day on a tie.
        recent_first = event[volatile.index].to_numpy(dtype=float)[::-1]
        magnitude = np.where(np.isnan(recent_first), -1.0, np.abs(recent_first))
        rows = np.argmax(magnitude, axis=0)
        event_return = pd.Series(
            recent_first[rows, np.arange(len(volatile))], index=volatile.index
        )

        is_event = event_return.abs() >= EVENT_THRESHOLD * volatile
        longs = event_return[is_event & (event_return > 0.0)].index
        shorts = event_return[is_event & (event_return < 0.0)].index

        long_weight = SIDE_GROSS / max(len(longs), MIN_NAMES_PER_SIDE)
        short_weight = -SIDE_GROSS / max(len(shorts), MIN_NAMES_PER_SIDE)

        target = {ticker: float(long_weight) for ticker in longs}
        target.update({ticker: float(short_weight) for ticker in shorts})
        return target

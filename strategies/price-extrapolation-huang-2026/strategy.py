"""Multi-horizon price extrapolation, long-short S&P 500.

Paper: "Snapshots of Extrapolation: Price versus Value" (2026), Practical
Applications, derived from research by Huang, D., Zhang, H., Zhou, G. and
Zhu, Y. doi:10.3905/snp.2026.jpm.066

Rules (meta.json "rules"):
1. Rebalance on the last session of each month, using only daily adjusted closes
   up to and including that day. The stocks considered are the S&P 500 members
   supplied on the decision date.
2. A month-end is the last session of a calendar month in the price window; the
   decision date is the latest month-end.
3. For a stock at a month-end, compute seven trend variables: the simple average
   of its last L daily closes (including the month-end close) divided by the
   month-end close, for L = 3, 5, 10, 20, 50, 100 and 200 sessions. A stock has
   these variables only if all of its last 200 closes up to that month-end are
   present.
4. For each of the 12 most recent completed month-to-month periods, ending at or
   before the decision date, run an ordinary least squares regression across
   stocks, with an intercept, of the stock's return from the earlier month-end
   close to the later month-end close on its seven trend variables measured at
   the earlier month-end. Use the decision date's members that have both the
   variables and the return.
5. A regression is valid only if it has at least 100 stocks. Average each of the
   seven slope coefficients, with equal weights, over the 12 regressions.
6. Each eligible stock's forecast is the sum of the seven average slopes times
   its trend variables at the decision date (the intercept is left out, as it
   does not change the ranking).
7. Rank eligible stocks by forecast and let n be one tenth of their number,
   rounded down. Buy the n highest, each with weight +1.0/n, and short the n
   lowest, each with weight -1.0/n (100% long and 100% short). All other stocks
   have zero weight.
8. If any of the 12 regressions is not valid, or fewer than 100 stocks are
   eligible at the decision date, hold no positions.

Implementation notes
* The last row of the window is always treated as the latest month-end. The
  engine's one forced initial decision is not a month-end; there the decision
  date stands in for it, and it closes the 12th regression period.
* Closes are not forward-filled: a missing close among the last 200 makes the
  trend variables missing.
* lookback = 470 sessions covers 13 month-ends (about 253 sessions apart from
  first to last) plus the 200 closes needed at the earliest one.
* Ranking ties are broken by ticker name.
* Weights are scaled by 0.999999 so floating-point rounding cannot push gross
  exposure above 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZONS = (3, 5, 10, 20, 50, 100, 200)
MAX_HORIZON = 200
PERIODS = 12
MIN_STOCKS = 100
GROSS_SCALE = 0.999999


def trend_variables(closes: np.ndarray, end: int) -> np.ndarray:
    """Stocks x horizons matrix of moving average / close at row ``end``.

    A stock with any missing close in the last MAX_HORIZON rows gets NaN in the
    longest-horizon column, which makes it ineligible.
    """
    averages = [closes[end - n + 1 : end + 1].mean(axis=0) for n in HORIZONS]
    return np.column_stack(averages) / closes[end][:, None]


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 470

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices.to_numpy(dtype=float)
        month = np.asarray(prices.index.year * 12 + prices.index.month)
        month_ends = np.flatnonzero(np.append(month[1:] != month[:-1], True))
        if len(month_ends) < PERIODS + 1:
            return {}
        month_ends = month_ends[-(PERIODS + 1):]
        if month_ends[0] < MAX_HORIZON - 1:
            return {}

        slopes = []
        for start, end in zip(month_ends[:-1], month_ends[1:]):
            features = trend_variables(closes, start)
            returns = closes[end] / closes[start] - 1.0
            usable = np.isfinite(features).all(axis=1) & np.isfinite(returns)
            count = int(usable.sum())
            if count < MIN_STOCKS:
                return {}
            design = np.column_stack([np.ones(count), features[usable]])
            coefficients = np.linalg.lstsq(design, returns[usable], rcond=None)[0]
            slopes.append(coefficients[1:])
        mean_slopes = np.mean(slopes, axis=0)

        current = trend_variables(closes, month_ends[-1])
        eligible = np.isfinite(current).all(axis=1)
        if int(eligible.sum()) < MIN_STOCKS:
            return {}
        forecast = current[eligible] @ mean_slopes
        tickers = prices.columns[eligible]

        ranked = sorted(zip((-forecast).tolist(), tickers))
        n = len(ranked) // 10
        weight = GROSS_SCALE / n
        target = {ticker: weight for _, ticker in ranked[:n]}
        target.update({ticker: -weight for _, ticker in ranked[-n:]})
        return target

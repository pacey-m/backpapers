"""Market illiquidity and the small-versus-large spread.

Paper: Amihud, Y. (2002), "Illiquidity and stock returns: cross-section and
time-series effects", Journal of Financial Markets 5(1), 31-56.
doi:10.1016/s1386-4181(01)00024-6

Rules (meta.json "rules"):
1. Use one-day regular-session bars (close and volume) and make one decision per
   day at the close. Act only on the first session of each calendar month; on
   every other day return 'no change'. Orders fill at the next session's open.
2. For each of the nine sector ETFs (XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV,
   XLY) and each day, compute the absolute close-to-close return divided by
   dollar volume (close times share volume). Skip days with zero or missing
   volume.
3. For each completed calendar month, take each ETF's average of those daily
   ratios (at least 15 valid days required), then average across the nine ETFs.
   The natural logarithm of this figure is the month's market illiquidity x. The
   current, incomplete month is never used.
4. Take up to the last 30 completed monthly values of x. At least 18 are
   required; with fewer, hold no position.
5. Fit by ordinary least squares the regression x(m) = c0 + c1 * x(m-1) on those
   months. The expected illiquidity for the new month is
   c0 + c1 * x(last completed month).
6. Compare the expected value with the simple average of x over the last 12
   completed months.
7. If the expected value is above that average, set IWM to +1.0 and SPY to -1.0
   (long small, short large). Otherwise set IWM to -1.0 and SPY to +1.0.
8. All sector ETFs always have zero weight; they are signal inputs only. Hold
   the positions until the next monthly decision.

Implementation notes
* The first session of a month is a session whose calendar month differs from
  that of the previous bar, so no future calendar is needed.
* Close and volume are both split-adjusted by the engine, so dollar volume does
  not jump at a split. Closes are also dividend-adjusted, as supplied.
* A month's x needs all nine ETFs to have at least 15 valid days; otherwise that
  month is missing.
* Data limit: intraday data starts on 2016-01-04, so lookback is 500 sessions.
  This holds about 23 completed months, so rule 4's upper limit of 30 months is
  never reached. The regression uses the months the window holds.
* The oldest calendar month in the window may be cut off (and its first day has
  no return), so it is not used.
* The regression uses only pairs of consecutive months that both lie within the
  months used.
* No position is held if the last completed month has no x, or if the regression
  is degenerate (no variation in the lagged x).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
SMALL = "IWM"
LARGE = "SPY"
MIN_DAYS = 15
REGRESSION_MONTHS = 30
MIN_MONTHS = 18
AVERAGE_MONTHS = 12


class Strategy(BaseStrategy):
    universe = ["IWM", "SPY", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "I"
    decision_times = ["close"]
    bar = "1Day"
    fields = ["close", "volume"]
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < 2:
            return None
        month = np.asarray(prices.index.year) * 12 + np.asarray(prices.index.month)
        if month[-1] == month[-2]:
            return None

        close = prices["close"][SECTORS]
        dollar_volume = close * prices["volume"][SECTORS]
        daily_return = close / close.shift(1) - 1.0
        ratio = daily_return.abs() / dollar_volume.where(dollar_volume > 0)

        completed = month < month[-1]
        grouped = ratio.loc[completed].groupby(month[completed])
        monthly = grouped.mean().where(grouped.count() >= MIN_DAYS)
        illiquidity = monthly.iloc[1:].mean(axis=1, skipna=False)
        x = np.log(illiquidity.where(illiquidity > 0)).iloc[-REGRESSION_MONTHS:]

        if int(x.count()) < MIN_MONTHS or np.isnan(x.iloc[-1]):
            return {}

        pairs = pd.DataFrame({"current": x, "lag": x.shift(1)}).dropna()
        current = pairs["current"].to_numpy()
        lag = pairs["lag"].to_numpy()
        if len(lag) < 2 or np.ptp(lag) <= 0.0:
            return {}
        deviation = lag - lag.mean()
        c1 = float(np.dot(deviation, current - current.mean()) / np.dot(deviation, deviation))
        c0 = float(current.mean() - c1 * lag.mean())

        expected = c0 + c1 * float(x.iloc[-1])
        average = float(x.iloc[-AVERAGE_MONTHS:].mean())
        side = 1.0 if expected > average else -1.0
        return {SMALL: side, LARGE: -side}

"""Market timing with asset price levels and the yield spread.

Paper: Keim, D. B. and Stambaugh, R. F. (1986), "Predicting returns in the stock
and bond markets", Journal of Financial Economics 17(2), 357-390.
doi:10.1016/0304-405x(86)90070-x

Rules (meta.json "rules"):
1. Decide on the last session of each month, using only data up to and including
   that day's close.
2. Large-stock signal: compute the simple average of the last 500 daily closes of
   ^GSPC (including today). The signal is on (1) if today's ^GSPC close is below
   that average, otherwise off (0).
3. Small-stock signal: compute the simple average of the last 500 daily closes of
   ^RUT (including today). The signal is on (1) if today's ^RUT close is below
   that average, otherwise off (0).
4. Yield-spread signal: on each day, the spread is the ^TNX close minus the ^IRX
   close (10-year minus 3-month Treasury yield), using days where both are
   available. The signal is on (1) if the latest spread is above the simple
   average of the last 500 daily spread values (including the latest), otherwise
   off (0).
5. The weight in IWM is the number of signals that are on divided by 3 (0, 1/3,
   2/3 or 1). The rest stays in cash. There is no shorting or leverage, and all
   signal-only tickers have weight 0.
6. If a signal has fewer than 400 observations available, it counts as off. If it
   has between 400 and 499, average over those available.
7. The strategy is expected to be fully out of the market in a substantial share
   of months (roughly a third or more), and to hold well under 100% on average.

Implementation notes
* Each signal uses its own non-missing series: NaNs are dropped before taking the
  last 500 values. The spread is defined only on dates where both yields exist.
  "Today's" value is the latest available one in that series.
* The yields are compared as differences (percentage points), never as ratios.
* "Below" and "above" are strict inequalities.
* Rule 7 describes the expected behaviour and adds no trading condition.
* lookback = 520 sessions leaves room for missing days (for example bond market
  holidays in the yield series) while still giving 500 observations.
* The engine's one forced initial decision before OOS_START is not a month-end;
  the same signals are applied to the data available on that date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
MIN_OBS = 400
N_SIGNALS = 3

TRADED = "IWM"
LARGE = "^GSPC"
SMALL = "^RUT"
LONG_YIELD = "^TNX"
SHORT_YIELD = "^IRX"


def _below_average(series: pd.Series) -> bool:
    values = series.dropna().iloc[-WINDOW:]
    if len(values) < MIN_OBS:
        return False
    return bool(values.iloc[-1] < values.mean())


def _above_average(series: pd.Series) -> bool:
    values = series.dropna().iloc[-WINDOW:]
    if len(values) < MIN_OBS:
        return False
    return bool(values.iloc[-1] > values.mean())


class Strategy(BaseStrategy):
    universe = ["IWM", "^GSPC", "^RUT", "^TNX", "^IRX"]
    rebalance = "M"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        spread = prices[LONG_YIELD] - prices[SHORT_YIELD]
        signals_on = (
            int(_below_average(prices[LARGE]))
            + int(_below_average(prices[SMALL]))
            + int(_above_average(spread))
        )
        target = {ticker: 0.0 for ticker in self.universe}
        target[TRADED] = signals_on / N_SIGNALS
        return target

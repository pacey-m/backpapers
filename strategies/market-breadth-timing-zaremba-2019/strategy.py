"""Market breadth timing of the S&P 500.

Paper: Zaremba, A., Szyszka, A., Karathanasopoulos, A. and Mikutowski, M.
(2019), "Herding for Profits: Market Breadth and the Cross-Section of Global
Equity Returns", Economic Modelling. doi:10.1016/j.econmod.2020.04.006

Rules (meta.json "rules"):
1. Decide on the last session of each week.
2. On each decision date, take the adjusted closes of that day's S&P 500
   members over the last 500 sessions, dropping any stock with missing data in
   the window.
3. For each session t in the window with at least 21 sessions before it,
   compute the 21-session return of each stock. Breadth(t) = (number of stocks
   with a positive 21-session return minus number with a negative one) divided
   by the number of stocks.
4. Compute the median of Breadth(t) over all sessions in the window before the
   current date (about 450 values).
5. If the current Breadth is above that median, target weight +1.0 in SPY;
   otherwise hold 0 (cash, no interest).
6. Expected to be out of the market roughly 40-50% of the time.
7. All other weights are 0.

Implementation notes
* The members are every column of ``prices`` except SPY, which is only traded.
  A stock with any NaN in the 500-session window is dropped entirely.
* The 21-session return at session t is close(t) / close(t-21) - 1. A stock
  with a zero return counts in the denominator but in neither the positive nor
  the negative count.
* With a full 500-row window there are 479 breadth values; the median is taken
  over the 478 before the decision date (the current value is excluded).
  "Above" is strict: a breadth equal to the median means cash.
* Degenerate-data guards (from the extraction notes, not trading rules): with
  fewer than 100 valid stocks, or too little history to compute a current
  breadth and at least one earlier value, the strategy holds 0.
* The target is re-sent every week; with a single position at 1.0 or 0.0 the
  weekly rebalance trades almost nothing when the signal is unchanged.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "SPY"
HORIZON = 21
WINDOW = 500
MIN_STOCKS = 100
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "W"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-WINDOW:]
        members = window.loc[:, window.columns != TRADED].dropna(axis=1, how="any")
        n_stocks = members.shape[1]
        if n_stocks < MIN_STOCKS or len(members) < HORIZON + 2:
            return {TRADED: 0.0}

        returns = (members / members.shift(HORIZON) - 1.0).iloc[HORIZON:].to_numpy()
        breadth = ((returns > 0).sum(axis=1) - (returns < 0).sum(axis=1)) / n_stocks

        current = float(breadth[-1])
        earlier = breadth[:-1]
        if len(earlier) == 0 or not np.isfinite(current):
            return {TRADED: 0.0}
        median = float(np.median(earlier))

        return {TRADED: LONG_WEIGHT if current > median else 0.0}

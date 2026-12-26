"""Volatility-regime timing of the equity risk premium (adaptive markets).

Paper: Lo, A. W. (2012), "Adaptive Markets and the New World Order (corrected
May 2012)", Financial Analysts Journal 68(2). doi:10.2469/faj.v68.n2.6

The paper's abstract gives no trading rule. The rules below are the test of its
claim written in meta.json, not a rule taken from the paper.

Rules (meta.json "rules"):
1. Decide on the last session of each week, using SPY adjusted daily closes up
   to and including that date.
2. Compute daily simple returns. For each session, realised volatility is the
   sample standard deviation of the latest 21 daily returns.
3. Take the current realised volatility (at the decision date) and the median of
   the daily realised volatility values over the latest 504 sessions, including
   the decision date.
4. If current volatility is less than or equal to that median, set the SPY
   weight to 1.0 (100% of NAV).
5. Otherwise set the SPY weight to 0 and hold everything in cash. There is no
   leverage and no short position.
6. If fewer than 525 closes are available (21 returns for each of 504
   volatility values), hold cash.
7. The strategy is expected to be out of the market roughly 40% to 50% of the
   time.

Implementation notes
* Rule 7 describes the expected behaviour and is not a trading condition, so
  nothing in the code enforces it.
* Volatility is not annualised: scaling both sides of the comparison by the same
  factor would not change the result.
* A tie with the median counts as invested.
* The engine's one forced initial decision, before the start of reporting, need
  not be a week-end; the same rule is applied there.
* lookback = 525 closes, which gives exactly 504 volatility values.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 21
MEDIAN_WINDOW = 504
MIN_CLOSES = VOL_WINDOW + MEDIAN_WINDOW  # 525


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "W"
    lookback = MIN_CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices["SPY"].dropna()
        if len(close) < MIN_CLOSES:
            return {"SPY": 0.0}

        returns = close.pct_change().dropna()
        vol = returns.rolling(VOL_WINDOW).std().dropna()
        current = float(vol.iloc[-1])
        median = float(vol.iloc[-MEDIAN_WINDOW:].median())
        return {"SPY": 1.0 if current <= median else 0.0}

"""Bad-times dividend-yield proxy timing on SPY.

Paper: Gonzalo, J. and Pitarakis, J.-Y. (2012), "Regime-Specific Predictability
in Predictive Regressions", Journal of Business and Economic Statistics.
doi:10.1080/07350015.2011.652053

Rules (meta.json "rules"):
1. At each month-end (last NYSE session), compute SPY's 10-month simple moving
   average from month-end closes (current month-end and the nine before).
2. Bad regime = SPY's close is below that 10-month average.
3. Yield proxy = SPY's close divided by the mean of its daily closes over the
   last 500 sessions. A high yield corresponds to a ratio below 1.0.
4. If the regime is bad AND the ratio is below 1.0, set SPY weight to 1.0 until
   the next month-end decision; otherwise set the weight to 0 (cash, no
   interest).
5. Trades execute at the next session's close (handled by the engine). The
   strategy is expected to be out of the market most of the time, since it is
   only invested in bad, cheap regimes.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the last row, so it is the "current month-end close".
  (The engine's one forced initial decision is not a month-end; there the latest
  close stands in for it.)
* lookback = 500 sessions: exactly the 500 daily closes the ratio needs, and
  about 24 month-ends, more than the 10 the moving average needs.
* If fewer than 500 priced sessions (or fewer than 10 month-ends) are
  available, the weight is 0, as the extraction notes specify.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
YIELD_WINDOW = 500
RATIO_THRESHOLD = 1.0
WEIGHT_IN = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "M"
    lookback = YIELD_WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        spy = prices["SPY"].dropna()
        if len(spy) < YIELD_WINDOW:
            return {"SPY": 0.0}

        month_end = spy.groupby(spy.index.to_period("M")).last()
        if len(month_end) < SMA_MONTHS:
            return {"SPY": 0.0}

        close = float(spy.iloc[-1])
        sma = float(month_end.iloc[-SMA_MONTHS:].mean())
        long_mean = float(spy.iloc[-YIELD_WINDOW:].mean())
        if long_mean <= 0.0:
            return {"SPY": 0.0}

        bad_regime = close < sma
        cheap = close / long_mean < RATIO_THRESHOLD
        return {"SPY": WEIGHT_IN if (bad_regime and cheap) else 0.0}

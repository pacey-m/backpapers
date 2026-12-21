"""Smart beta factor timing with combined cycle and relative-strength signals.

Paper: Hodges, P., Hogan, K., Peterson, J. R. and Ang, A. (2017), "Factor
Timing with Cross-Sectional and Time-Series Predictors", The Journal of
Portfolio Management 44(1), 30-43. doi:10.3905/jpm.2017.44.1.030

Rules (meta.json "rules"):
1. Universe: factor ETFs IWM (size), VLUE (value), MTUM (momentum), QUAL
   (quality), USMV (min-vol); hedge ETF SPY. Decide at each month-end close
   using month-end closes.
2. Cycle signal (shared by all factors): regime = +1 (expansion) if SPY
   month-end close is above its 10-month simple moving average of month-end
   closes, otherwise -1 (contraction).
3. Cycle vote per factor: for IWM, VLUE and MTUM the vote equals the regime;
   for QUAL and USMV the vote equals minus the regime.
4. Relative-strength vote per factor: compute the factor ETF's return minus
   SPY's return over the past 12 months, skipping the most recent month
   (month t-12 to t-1). Vote = +1 if positive, otherwise -1.
5. Score per factor = (cycle vote + relative-strength vote) / 2, which is
   -1, 0 or +1.
6. Weights: factor ETF weight = 0.18 * score; SPY weight = minus the sum of
   all factor ETF weights (the hedge, so each spread is factor minus SPY).
   Gross exposure is at most 1.8, which respects the cap of 2. A score of 0
   means no position in that factor.
7. Expected to be flat in a factor when the two votes disagree, which happens
   roughly half the time.

Implementation notes
* Month-end closes are the last close of each calendar month in the window;
  the decision date's close is the latest row and stands in for the current
  month-end (also at the engine's forced first decision, which is not a
  month-end).
* The 10-month SMA includes the current month-end close (rows -10..-1).
* Relative strength over months t-12 to t-1: return from the month-end close
  13 rows back (index -13) to the month-end close one month back (index -2).
* If a factor's data is missing (NaN or too few month-ends), its score is 0.
  If SPY's regime or return cannot be computed, every score is 0 (flat).
* lookback = 300 sessions (about 14 months) always contains 13 month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
PRO_CYCLICAL = ["IWM", "VLUE", "MTUM"]
DEFENSIVE = ["QUAL", "USMV"]
FACTORS = PRO_CYCLICAL + DEFENSIVE
SMA_MONTHS = 10
RS_MONTHS = 13  # month-end closes needed for the t-12 .. t-1 return
FACTOR_WEIGHT = 0.18


def _valid(x: float) -> bool:
    return x is not None and math.isfinite(x) and x > 0.0


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "VLUE", "MTUM", "QUAL", "USMV"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < RS_MONTHS:
            return flat

        spy = month_end[HEDGE]
        spy_sma_window = spy.iloc[-SMA_MONTHS:]
        spy_start, spy_end = float(spy.iloc[-RS_MONTHS]), float(spy.iloc[-2])
        if spy_sma_window.isna().any() or not (_valid(spy_start) and _valid(spy_end)):
            return flat
        regime = 1.0 if float(spy.iloc[-1]) > float(spy_sma_window.mean()) else -1.0
        spy_ret = spy_end / spy_start - 1.0

        result: dict[str, float] = {}
        for t in FACTORS:
            start, end = float(month_end[t].iloc[-RS_MONTHS]), float(month_end[t].iloc[-2])
            if not (_valid(start) and _valid(end)):
                result[t] = 0.0
                continue
            cycle_vote = regime if t in PRO_CYCLICAL else -regime
            rs_vote = 1.0 if (end / start - 1.0) - spy_ret > 0.0 else -1.0
            score = (cycle_vote + rs_vote) / 2.0
            result[t] = float(FACTOR_WEIGHT * score)

        result[HEDGE] = float(-sum(result.values()))
        return result

"""Treasury duration timing on the 3-month trend in the 10-year yield.

Paper: Yu (2026), "Treasury Macro Lab: What drove Treasury losses, and which
hedges helped?", Figshare. doi:10.6084/m9.figshare.35528314.v1

Rules (meta.json "rules"):
1. Signal data: the 10-year Treasury yield, taken from the daily closes of ^TNX
   (never traded, weight 0). Use only the sessions that have a value.
2. On each session t, compute the change in the 10-year yield over 63 sessions,
   y(t) minus y(t-63). The signal is the negative of its sign: +1 if the yield
   fell, -1 if it rose, 0 if unchanged.
3. The target duration is 6 years plus 4 times the signal: 10 years, 6 years or
   2 years.
4. Express the target as long-only market weights on the two adjacent maturity
   points (2, 5 and 10 years) that give that duration with total weight 100%. A
   10-year target is 100% in the 10-year point, a 2-year target is 100% in the
   2-year point, and a 6-year target is 80% in the 5-year and 20% in the 10-year
   point.
5. Convert each maturity point into its ETF so that the duration is preserved:
   ETF weight = point weight times point maturity divided by an assumed ETF
   duration of 1.9 (SHY), 4.4 (IEI) or 7.2 (IEF) (our choice). This gives IEF
   1.389 for a 10-year target; SHY 1.053 for a 2-year target; and IEI 0.909 plus
   IEF 0.278 for a 6-year target. All other weights are zero, and weight above
   100% is financed by borrowing.
6. Decide every session at the close and trade at the next session's close. The
   target weights are restated daily.

Implementation notes
* Missing ^TNX values are dropped before the 63-session difference, so the
  sessions are counted over those with a value (64 values are needed). If the
  decision date has no value, the latest earlier one is used.
* An absolute yield change below 1e-9 counts as unchanged.
* With fewer than 64 values, all weights are zero.
* The ETF weights are computed from the formula, not from the rounded figures.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_TICKER = "^TNX"
TREND_SESSIONS = 63
ZERO_TOLERANCE = 1e-9
BASE_DURATION = 6.0
DURATION_TILT = 4.0
SHORT_POINT, MIDDLE_POINT, LONG_POINT = 2.0, 5.0, 10.0
POINT_ETF = {SHORT_POINT: "SHY", MIDDLE_POINT: "IEI", LONG_POINT: "IEF"}
ETF_DURATION = {"SHY": 1.9, "IEI": 4.4, "IEF": 7.2}


class Strategy(BaseStrategy):
    universe = ["SHY", "IEI", "IEF", "^TNX"]
    rebalance = "D"
    lookback = 100

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        yields = prices[SIGNAL_TICKER].dropna()
        if len(yields) < TREND_SESSIONS + 1:
            return target

        change = float(yields.iloc[-1] - yields.iloc[-1 - TREND_SESSIONS])
        if abs(change) < ZERO_TOLERANCE:
            signal = 0.0
        elif change < 0.0:
            signal = 1.0
        else:
            signal = -1.0
        duration = BASE_DURATION + DURATION_TILT * signal

        # Weights on the two maturity points that bracket the target duration.
        if duration >= MIDDLE_POINT:
            lower, upper = MIDDLE_POINT, LONG_POINT
        else:
            lower, upper = SHORT_POINT, MIDDLE_POINT
        upper_weight = (duration - lower) / (upper - lower)
        point_weights = {lower: 1.0 - upper_weight, upper: upper_weight}

        for point, weight in point_weights.items():
            etf = POINT_ETF[point]
            target[etf] = float(weight * point / ETF_DURATION[etf])
        return target

"""Treasury timing on inflation versus growth uncertainty.

Paper: Bansal, R. and Shaliastovich, I. (2013), "A Long-Run Risks Explanation of
Predictability Puzzles in Bond and Currency Markets", Review of Financial
Studies 26(1), 1-33. doi:10.1093/rfs/hhs108

Rules (meta.json "rules"):
1. Decide on the last session of each month, using daily adjusted closes up to
   and including that session.
2. Inflation-news series: each day, the simple daily return of TIP minus the
   simple daily return of IEF (a proxy for changes in expected inflation).
3. Inflation uncertainty: the rolling 63-session sample standard deviation of
   the inflation-news series.
4. Growth uncertainty: the rolling 63-session sample standard deviation of SPY's
   simple daily returns.
5. Standardise each uncertainty measure separately: take its value on the
   decision date, subtract the mean of its last 504 daily values (including the
   current one), and divide by the sample standard deviation of those 504 values.
6. Signal = standardised inflation uncertainty minus standardised growth
   uncertainty.
7. If the signal is positive, set IEF to +100% of NAV. If it is negative, set
   IEF to -100% of NAV. If it is exactly zero, or there is not enough history to
   compute it, hold nothing.
8. TIP and SPY always have zero weight. Hold the position until the next
   month-end decision.

Implementation notes
* Daily returns come from the aligned IEF, TIP and SPY closes; rows with a
  missing value are dropped.
* 504 values of a 63-session standard deviation need 566 returns (567 closes),
  so lookback = 600 is enough.
* "Not enough history" also covers a standardisation window whose standard
  deviation is zero or not finite.
* The engine's one forced initial decision, before the out-of-sample start, is
  not a month-end; there the latest close is used.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 63
STANDARDISE_WINDOW = 504
POSITION = 1.0


def _standardised(series: pd.Series) -> float | None:
    """Latest value's z-score against the last STANDARDISE_WINDOW values."""
    if len(series) < STANDARDISE_WINDOW:
        return None
    window = series.iloc[-STANDARDISE_WINDOW:]
    sd = float(window.std(ddof=1))
    if not math.isfinite(sd) or sd <= 0.0:
        return None
    return (float(window.iloc[-1]) - float(window.mean())) / sd


class Strategy(BaseStrategy):
    universe = ["IEF", "TIP", "SPY"]
    rebalance = "M"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {"IEF": 0.0, "TIP": 0.0, "SPY": 0.0}
        returns = prices[["IEF", "TIP", "SPY"]].pct_change().dropna()

        inflation_news = returns["TIP"] - returns["IEF"]
        inflation_unc = inflation_news.rolling(VOL_WINDOW).std(ddof=1).dropna()
        growth_unc = returns["SPY"].rolling(VOL_WINDOW).std(ddof=1).dropna()

        inflation_z = _standardised(inflation_unc)
        growth_z = _standardised(growth_unc)
        if inflation_z is None or growth_z is None:
            return flat

        signal = inflation_z - growth_z
        if signal > 0.0:
            return {**flat, "IEF": POSITION}
        if signal < 0.0:
            return {**flat, "IEF": -POSITION}
        return flat

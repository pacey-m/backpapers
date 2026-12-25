"""Variance-ratio regime switch on multi-asset futures.

Paper: Pannala, H. (2026), "When Are Stock Markets Predictable? Evidence Across
Time, Firm Size, and Market Development", American Journal for Young Scientists
3(1). doi:10.67194/ajfys.v3i1.001
(The paper only measures variance ratios. The trading rule below is our own
adaptation of its statistic.)

Rules (meta.json "rules"):
1. Markets: ES=F, NQ=F, ZN=F, GC=F. Decision daily at the close; trades fill at
   the next session's close.
2. For each market compute daily log returns r_t from the back-adjusted futures
   close.
3. Over the latest 250 daily returns, compute
   VR(5) = Var(5-day overlapping sum of r) / (5 * Var(r)), using sample
   variances (ddof=1) of the 1-day returns and of the overlapping 5-day returns.
4. Compute the 5-day return R5 = sum of the last 5 daily log returns.
5. If VR(5) > 1.05, the signal is sign(R5). If VR(5) < 0.95, the signal is
   -sign(R5). Otherwise the signal is 0 (flat). If R5 is exactly 0, the signal
   is 0.
6. Weight per market = signal * 0.25 (notional, as a fraction of NAV), so the
   gross exposure is at most 1.0. Weights are recomputed every day, with no
   stops. Flat markets keep zero weight and the rest of the capital stays in cash.
7. Expected to be flat in a market a meaningful share of the time (VR within
   0.95-1.05).

Implementation notes
* Log returns come from ratios of consecutive back-adjusted closes, so the
  scaling of the back-adjustment does not matter.
* The overlapping 5-day sums are built inside the same 250-return window, which
  gives 246 sums.
* A market with fewer than 251 valid closes in the window (250 returns), or with
  zero or non-finite variance, gets weight 0.
* Weights are not normalised by the number of active markets.
* lookback = 300 sessions leaves room above the 251 closes the rule needs.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250
HORIZON = 5
VR_HIGH = 1.05
VR_LOW = 0.95
SLICE = 0.25


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "ZN=F", "GC=F"]
    rebalance = "D"
    lookback = 300

    @staticmethod
    def _signal(close: pd.Series) -> float:
        close = close.dropna()
        if len(close) < WINDOW + 1 or (close <= 0).any():
            return 0.0
        r = np.log(close / close.shift(1)).iloc[-WINDOW:]
        if len(r) < WINDOW or not np.isfinite(r.to_numpy()).all():
            return 0.0
        var1 = float(r.var(ddof=1))
        sums = r.rolling(HORIZON).sum().dropna()
        var5 = float(sums.var(ddof=1))
        if not (np.isfinite(var1) and np.isfinite(var5)) or var1 <= 0.0:
            return 0.0
        vr = var5 / (HORIZON * var1)
        r5 = float(r.iloc[-HORIZON:].sum())
        direction = float(np.sign(r5))
        if vr > VR_HIGH:
            return direction
        if vr < VR_LOW:
            return -direction
        return 0.0

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {t: float(SLICE * self._signal(prices[t])) for t in self.universe}

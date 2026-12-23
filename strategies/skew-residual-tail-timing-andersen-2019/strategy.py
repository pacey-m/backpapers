"""Tail-risk premium proxy (SKEW orthogonal to VIX) timing of the S&P 500.

Paper: Andersen, T. G., Fusari, N. and Todorov, V. (2019), "The Pricing of Tail
Risk and the Equity Premium: Evidence From International Option Markets",
Journal of Business and Economic Statistics. doi:10.1080/07350015.2018.1564318

Rules (meta.json "rules"):
1. Rebalance on the last session of each week. Signals use only data up to and
   including that day's close.
2. Take the last 500 sessions of daily closes of ^SKEW and ^VIX (use fewer, but
   at least 250, if less history is available; otherwise stay in cash).
3. Fit an ordinary least squares regression SKEW_t = a + b*VIX_t over that window.
4. Compute the residual for each day in the window. Smooth it with the
   10-session average of residuals ending on the decision date, and call this
   the tail signal.
5. If the tail signal is greater than 0, hold SPY at weight +1.0. Otherwise hold
   cash (weight 0).
6. Cash earns nothing. ^VIX and ^SKEW always have weight 0. Expect to be out of
   the market about half the time.

Implementation notes
* ^SKEW, ^VIX and SPY are aligned on common sessions and rows with any NaN are
  dropped before the regression. With fewer than 250 aligned rows the strategy
  holds cash.
* The regression is fitted on the (up to) 500 aligned rows; the residuals of
  that single fit on the last 10 aligned rows are averaged into the tail signal.
  If the last aligned row is not the decision date (a missing close that day),
  the latest available aligned rows are used (simplest reading).
* If VIX has zero variance in the window (degenerate fit), the strategy holds cash.
* The weekly rebalance re-sends the target every week (a schedule, not
  entry/exit rules); an unchanged SPY weight is re-set to 1.0 at each rebalance.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
MIN_OBS = 250
SMOOTH = 10
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX", "^SKEW"]
    rebalance = "W"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {"SPY": 0.0, "^VIX": 0.0, "^SKEW": 0.0}

        data = prices[["SPY", "^VIX", "^SKEW"]].dropna().iloc[-WINDOW:]
        if len(data) < MIN_OBS:
            return cash

        vix = data["^VIX"].to_numpy(dtype=float)
        skew = data["^SKEW"].to_numpy(dtype=float)
        vix_dev = vix - vix.mean()
        var_vix = float((vix_dev ** 2).sum())
        if not np.isfinite(var_vix) or var_vix <= 0.0:
            return cash

        b = float((vix_dev * (skew - skew.mean())).sum()) / var_vix
        a = float(skew.mean()) - b * float(vix.mean())
        residuals = skew - (a + b * vix)
        tail_signal = float(residuals[-SMOOTH:].mean())
        if not np.isfinite(tail_signal):
            return cash

        return {
            "SPY": LONG_WEIGHT if tail_signal > 0.0 else 0.0,
            "^VIX": 0.0,
            "^SKEW": 0.0,
        }

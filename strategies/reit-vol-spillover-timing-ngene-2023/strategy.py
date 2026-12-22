"""REIT volatility spillover timing of a stock-bond-commodity mix.

Paper: Ngene, G. M. and Wang, J. (2023), "Transitory and permanent shock
transmissions between real estate investment trusts and other assets: Evidence
from time-frequency decomposition and machine learning", Accounting and
Finance. doi:10.1111/acfi.13154

Rules (meta.json "rules"):
1. At each month-end, compute VNQ's realised volatility: the standard deviation
   of its last 21 daily log returns.
2. Compute the same 21-day volatility at every session over the previous 252
   sessions, and take the median of those values.
3. If the current VNQ volatility is at or below that median, the regime is
   risk-on: hold SPY, IEF and DBC at 1/3 of NAV each (long only).
4. Otherwise the regime is risk-off: hold no positions and keep 100% in cash
   (no interest earned). VNQ always has weight 0.
5. The strategy is expected to be in cash roughly half of the time.
6. Rebalance at month-end closes; trades execute at the next session's close.

Implementation notes
* Volatility is the sample standard deviation (ddof=1) of daily log returns,
  not annualised (annualising would not change the comparison).
* Ambiguity: "over the previous 252 sessions" is read as the 252 sessions
  ending at and including the decision date, so the median is taken over the
  252 latest 21-day volatility values (the current one included). This needs
  273 closes; with fewer, or with any NaN in the inputs, the strategy holds cash.
* The engine's forced first decision is not a month-end; the same rule is
  applied on that date with the latest close.
* lookback = 300 sessions comfortably covers the 273 closes required.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "VNQ"
TRADED = ["SPY", "IEF", "DBC"]
VOL_WINDOW = 21
MEDIAN_WINDOW = 252
WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["VNQ", "SPY", "IEF", "DBC"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {t: 0.0 for t in self.universe}
        vnq = prices[SIGNAL]
        if len(vnq) < VOL_WINDOW + MEDIAN_WINDOW:
            return cash
        log_ret = np.log(vnq).diff()
        vol = log_ret.rolling(VOL_WINDOW).std().iloc[-MEDIAN_WINDOW:]
        if vol.isna().any():
            return cash
        current = float(vol.iloc[-1])
        median = float(vol.median())
        if not (np.isfinite(current) and np.isfinite(median)):
            return cash
        if current <= median:
            out = dict(cash)
            for t in TRADED:
                out[t] = WEIGHT
            return out
        return cash

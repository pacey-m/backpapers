"""VIX term-structure (MCB) timing of the S&P 500.

Paper: Chen, X. and Gao, N. R.-W. (2020), "Revisiting Fama-French's asset
pricing model with an MCB volatility risk factor", The Journal of Risk
Finance. doi:10.1108/jrf-07-2019-0130

Rules (meta.json "rules"):
1. Each session compute ratio = close(^VIX3M) / close(^VIX).
2. Compute MA20 = simple average of the ratio over the last 20 sessions
   including today.
3. MCB = ratio - MA20.
4. If MCB > 0 on the decision date, target weight SPY = 1.0; otherwise
   SPY = 0 (cash, no interest).
5. Weights for ^VIX and ^VIX3M are always 0.
6. Decide daily at the close; the engine executes at the next session's close.
7. The strategy is expected to be out of the market roughly 40-50% of the time.

Implementation notes
* ^VIX and ^VIX3M are signals only and never receive a non-zero weight.
* Short gaps in the index closes are forward-filled (at most 5 sessions);
  the engine normally supplies complete prices, so this rarely matters.
* Until 20 valid ratio observations exist (or if today's ratio is not finite,
  e.g. a zero VIX close) the target is no position: SPY = 0.
* A 100% SPY position with no other holdings stays at 100% of NAV as prices
  drift, so when the target state (long or flat) equals the current state the
  strategy returns None (no trade) instead of re-sending the same weight. This
  is equivalent to the daily target rule and avoids needless trading costs.
* lookback = 30 sessions comfortably contains the 20 ratio observations.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MA_WINDOW = 20
FFILL_LIMIT = 5
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX", "^VIX3M"]
    rebalance = "D"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        filled = prices.ffill(limit=FFILL_LIMIT)
        vix = filled["^VIX"].where(filled["^VIX"] > 0)
        ratio = (filled["^VIX3M"] / vix).replace([np.inf, -np.inf], np.nan)

        recent = ratio.iloc[-MA_WINDOW:]
        today = ratio.iloc[-1]
        if len(recent) < MA_WINDOW or recent.isna().any() or not np.isfinite(today):
            want_long = False
        else:
            mcb = float(today) - float(recent.mean())
            want_long = mcb > 0.0

        is_long = ctx.holdings.get("SPY", 0.0) > 0.0
        if want_long == is_long:
            return None
        return {
            "SPY": LONG_WEIGHT if want_long else 0.0,
            "^VIX": 0.0,
            "^VIX3M": 0.0,
        }

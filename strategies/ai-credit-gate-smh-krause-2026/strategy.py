"""AI equities gated by high-yield credit conditions.

Paper: Krause, D. (2026), "The $3 Trillion Compute Gamble: Capital Intensity,
Depreciation Cliffs and Expected Returns in the AI Infrastructure Cycle",
SSRN working paper. doi:10.2139/ssrn.7813078

Rules (meta.json "rules"):
1. Rebalance on the last session of each week.
2. Credit proxy: ratio = HYG adjusted close / IEF adjusted close. A falling
   ratio means widening high-yield spreads.
3. Compute the 100-session simple moving average of the ratio, including the
   current session.
4. Also compute the 20-session change in the ratio.
5. Credit-on: the ratio is above its 100-session moving average AND its
   20-session change is >= -1%. In that case set SMH weight = +1.0.
6. Credit-off otherwise: set SMH weight = -0.3 (a partial short) to profit from
   the paper's negative forward-return finding.
7. HYG and IEF always have weight 0, and no other positions are held.
8. With fewer than 101 sessions of history, hold cash (all weights 0).
   Uninvested cash earns nothing.

Implementation notes
* The 20-session change is ratio_t / ratio_{t-20} - 1 (latest row against the
  row 20 sessions earlier).
* "Above" its moving average is a strict comparison; the change threshold is
  inclusive (>= -1%), as written.
* The SMH target weight is re-sent at every weekly decision (the rule sets the
  weight each week), so the position is rebalanced back to +1.0 or -0.3 weekly.
* If the latest ratio inputs are missing or non-positive, hold cash (rule 8's
  "not enough history" reading). The engine's forced first decision is not a
  week-end; the same rules apply there.
* lookback = 130 sessions, comfortably above the 101 needed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_WINDOW = 100
CHANGE_WINDOW = 20
CHANGE_THRESHOLD = -0.01
MIN_HISTORY = 101
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -0.3


class Strategy(BaseStrategy):
    universe = ["SMH", "HYG", "IEF"]
    rebalance = "W"
    lookback = 130

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {"SMH": 0.0, "HYG": 0.0, "IEF": 0.0}
        if len(prices) < MIN_HISTORY:
            return cash

        hyg = prices["HYG"]
        ief = prices["IEF"]
        ratio = (hyg / ief).iloc[-MIN_HISTORY:]
        if ratio.isna().any() or not (ratio > 0).all():
            return cash

        current = float(ratio.iloc[-1])
        sma = float(ratio.iloc[-SMA_WINDOW:].mean())
        change = current / float(ratio.iloc[-1 - CHANGE_WINDOW]) - 1.0
        if not (math.isfinite(current) and math.isfinite(sma) and math.isfinite(change)):
            return cash

        credit_on = current > sma and change >= CHANGE_THRESHOLD
        smh = LONG_WEIGHT if credit_on else SHORT_WEIGHT
        return {"SMH": float(smh), "HYG": 0.0, "IEF": 0.0}

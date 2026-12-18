"""60/40 portfolio with a 2% Bitcoin sleeve (GBTC).

Paper: Pomelnikov, A. and Werema, G. (2026), "Cryptocurrency as a New
Instrument of Investment Assets in the U.S. Market", Journal of Applied
Business and Economics. doi:10.33423/c2amr465

Rules (meta.json "rules"):
1. At each month-end, set target weights of 58.8% SPY, 39.2% AGG and 2% GBTC
   (the classical 60/40 mix scaled by 0.98, plus the 2% crypto sleeve).
2. Weights sum to 100%; there is no leverage and no shorting.
3. Rebalance back to these target weights every month-end.
4. There is no signal. The portfolio is always fully invested.

Implementation notes
* rebalance = "M": the engine calls ``weights`` on the last session of each
  month and trades back to the fixed targets, so drift is undone monthly. The
  engine's one forced initial decision (not a month-end) sets the same targets.
* No signal is computed, so a short lookback suffices.
* Defensive only (per the extraction notes): the engine guarantees no missing
  prices, but if GBTC's latest close were ever missing or non-positive, GBTC
  gets weight 0 and SPY/AGG keep their weights unchanged (the 2% sits in cash).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TARGETS = {"SPY": 0.588, "AGG": 0.392, "GBTC": 0.02}


class Strategy(BaseStrategy):
    universe = ["SPY", "AGG", "GBTC"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: float(w) for t, w in TARGETS.items()}
        last = prices["GBTC"].iloc[-1] if "GBTC" in prices.columns else float("nan")
        if not (isinstance(last, (int, float)) and math.isfinite(float(last)) and float(last) > 0.0):
            out["GBTC"] = 0.0
        return out

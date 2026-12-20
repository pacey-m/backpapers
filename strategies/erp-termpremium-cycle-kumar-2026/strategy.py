"""Equity Risk Premium vs Term Premium Cycle Rotation.

Paper: Kumar, P. and Rudin, A. (2026), "Bond and Stock Risk Premium Cycles:
Implications for Asset Allocation", The Journal of Portfolio Management.
doi:10.3905/jpm.2026.1.810

Rules (meta.json "rules"):
1. Decide at each month-end (last NYSE session) using daily closes.
   Lookback L = 126 sessions.
2. Equity premium change: erp_chg(t) = -ln(SPY_t / SPY_{t-126}). This is the
   earnings-yield proxy, assuming earnings are constant.
3. Term premium change: slope_t = ^TNX_t - ^IRX_t, both in percent.
   tp_chg(t) = slope_t - slope_{t-126}.
4. Build the history of 126-session changes of each series over the available
   window (about 700 sessions, using all sessions at which a 126-day change
   exists). Divide each current change by the standard deviation of its own
   history, giving z_erp and z_tp. Do not demean.
5. spread = z_erp - z_tp.
6. If spread > 0 (equity premium rising relative to term premium): weight
   SPY +0.5 and TLT -0.5.
7. If spread <= 0 (term premium rising relative to equity premium): weight
   TLT +0.5 and SPY -0.5.
8. ^TNX and ^IRX always have weight 0. Cash earns nothing. Gross exposure is
   1.0. The position is always long one leg and short the other.

Implementation notes
* lookback = 700 sessions: the window passed in is the "available window", and
  the change history is every row of it where a 126-session change exists
  (including the current date).
* "Do not demean" applies to the numerator: z = current change / std of the
  history. The standard deviation itself is pandas' sample std (ddof=1).
* Missing ^TNX / ^IRX values are forward-filled (extraction-step note).
* With fewer than 250 sessions in the window, or if a z-score cannot be
  computed (NaN or zero standard deviation), all weights are 0
  (extraction-step note; simplest reading for the degenerate case).
* The engine's forced first decision is not a month-end; the same rule is
  applied on that date.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZON = 126
MIN_SESSIONS = 250
LEG = 0.5

FLAT = {"SPY": 0.0, "TLT": 0.0, "^TNX": 0.0, "^IRX": 0.0}


class Strategy(BaseStrategy):
    universe = ["SPY", "TLT", "^TNX", "^IRX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MIN_SESSIONS:
            return dict(FLAT)

        spy = prices["SPY"]
        slope = prices["^TNX"].ffill() - prices["^IRX"].ffill()

        erp_chg = -np.log(spy / spy.shift(HORIZON))
        tp_chg = slope - slope.shift(HORIZON)

        erp_hist = erp_chg.dropna()
        tp_hist = tp_chg.dropna()
        if erp_hist.empty or tp_hist.empty:
            return dict(FLAT)

        erp_sd = float(erp_hist.std())
        tp_sd = float(tp_hist.std())
        erp_now = float(erp_chg.iloc[-1])
        tp_now = float(tp_chg.iloc[-1])
        values = [erp_sd, tp_sd, erp_now, tp_now]
        if any(not math.isfinite(v) for v in values) or erp_sd <= 0.0 or tp_sd <= 0.0:
            return dict(FLAT)

        spread = erp_now / erp_sd - tp_now / tp_sd
        if spread > 0.0:
            return {"SPY": LEG, "TLT": -LEG, "^TNX": 0.0, "^IRX": 0.0}
        return {"SPY": -LEG, "TLT": LEG, "^TNX": 0.0, "^IRX": 0.0}

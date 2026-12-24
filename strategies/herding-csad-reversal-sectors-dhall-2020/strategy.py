"""Sector herding (CSAD) dip-buying on SPY.

Paper: Dhall, R. and Singh, B. (2020), "The COVID-19 Pandemic and Herding
Behaviour: Evidence from India's Stock Market", Millennial Asia.
doi:10.1177/0976399620964635

Rules (meta.json "rules"):
1. Each session t, compute each sector ETF's daily close-to-close return and the
   market proxy Rm_t = equal-weighted mean of the nine sector returns.
2. CSAD_t = mean over the nine sectors of |r_i,t - Rm_t|.
3. Over the previous 250 sessions (excluding t), fit by OLS:
   CSAD = a + g1*|Rm| + g2*Rm^2. Predict the expected CSAD for today's Rm_t from
   the fit and call it pred_t.
4. Herding day: Rm_t <= -1.0% AND CSAD_t / pred_t < 0.9 (dispersion is at least
   10% below what the regression expects).
5. On a herding day, with no open position, go long SPY at weight 1.0. The trade
   executes at the next close.
6. Hold the position for 5 sessions after entry, then exit to cash (weight 0).
   While in a position, return no change. Do not add to or restart a position
   on a new herding day while one is open.
7. Otherwise stay in cash. The strategy is in the market roughly 5-10% of the time.
8. Never trade the sector ETFs: their weights are always 0.

Implementation notes
* The open position is read from ctx.holdings; the hold is counted with
  ctx.sessions_held. The exit order is sent on the decision date when 5
  sessions have passed since the entry session and, like every order, it
  executes at the next close.
* While SPY is held and fewer than 5 sessions have passed, the strategy returns
  None (no change) and does not look at new signals.
* With no position and no herding signal, the strategy returns None. Nothing is
  held, so that leaves the portfolio in cash. The sector ETFs are never held.
* The regression needs 250 prior CSAD values plus today's, so it needs 251
  returns (252 closes). lookback = 300 leaves a margin. There is no signal if
  there is too little history, any value is non-finite, the design matrix is
  rank-deficient (degenerate fit), or pred_t <= 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
TRADED = "SPY"
WINDOW = 250
RM_THRESHOLD = -0.01
RATIO_THRESHOLD = 0.9
HOLD_SESSIONS = 5
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        # Open position: hold for HOLD_SESSIONS, then exit; ignore new signals.
        if ctx.holdings.get(TRADED, 0.0) != 0.0:
            if ctx.sessions_held(TRADED, prices) >= HOLD_SESSIONS:
                return {TRADED: 0.0}
            return None

        if self._herding_day(prices):
            return {TRADED: WEIGHT}
        return None

    def _herding_day(self, prices: pd.DataFrame) -> bool:
        rets = prices[SECTORS].pct_change().iloc[1:]
        if len(rets) < WINDOW + 1:
            return False
        r = rets.to_numpy(dtype=float)[-(WINDOW + 1):]
        if not np.isfinite(r).all():
            return False

        rm = r.mean(axis=1)
        csad = np.abs(r - rm[:, None]).mean(axis=1)

        rm_hist, csad_hist = rm[:-1], csad[:-1]
        rm_t, csad_t = float(rm[-1]), float(csad[-1])
        if rm_t > RM_THRESHOLD:
            return False

        x = np.column_stack([np.ones(WINDOW), np.abs(rm_hist), rm_hist ** 2])
        coef, _, rank, _ = np.linalg.lstsq(x, csad_hist, rcond=None)
        if rank < 3 or not np.isfinite(coef).all():
            return False

        pred_t = float(coef[0] + coef[1] * abs(rm_t) + coef[2] * rm_t ** 2)
        if not np.isfinite(pred_t) or pred_t <= 0.0:
            return False
        return csad_t / pred_t < RATIO_THRESHOLD

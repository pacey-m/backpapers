"""Hidden-regime Bayesian trend filter on multi-asset futures.

Paper: Nguyen, D. (2026), "Exploratory Trend Following under a Hidden Regime
Switching Model", SSRN working paper. doi:10.2139/ssrn.7671642

Rules (meta.json "rules"):
1. Universe: ZN=F, GC=F, CL=F, 6E=F, ES=F. Decide daily on each session close.
   Each market is independent.
2. For each market, compute daily log returns of the back-adjusted front future
   from the available history (up to about 700 sessions).
3. Volatility: sigma_t is the standard deviation of the last 250 daily returns,
   annualised (x sqrt(252)). Where fewer than 250 returns exist, use all
   available but require at least 60.
4. Hidden states: bull drift mu1 = +0.5*sigma and bear drift mu0 = -0.5*sigma
   (annual units, scaled per market). The switching intensity is 1 per year in
   each direction, so the daily switch probability is q = 1/252.
5. Filter: set p = 0.5 at the start of the return window. For each daily return
   r in order: (a) predict p_pred = p*(1-q) + (1-p)*q; (b) compute the log
   likelihood ratio LLR = ((mu1-mu0)/sigma^2) * (r - ((mu1+mu0)/2)*dt) with
   dt = 1/252, and since the two drifts are symmetric, LLR = ((mu1-mu0)/sigma^2)*r;
   (c) update the posterior p = p_pred*exp(LLR) / (p_pred*exp(LLR) + (1-p_pred)).
   Clip LLR to [-20, 20]. Use the current sigma_t for the whole recursion.
6. Hysteresis: replay the recursion over the window starting flat. When flat,
   go long if p > 0.80. When long, go flat if p < 0.40. The state on the
   decision date is the replay's final state.
7. Weights: each market that is long gets +0.20 of NAV, and flat markets get 0.
   The rest stays in cash, so gross exposure is at most 1. No shorts.
8. Expected to be flat in a market a substantial part of the time.

Implementation notes
* The filter and hysteresis replay are recomputed from scratch on every
  decision over all returns in the window (lookback = 700 sessions, so up to
  699 returns); no state is kept between calls. The "return window" of rule 5
  is read as this whole available window.
* sigma uses the sample standard deviation (ddof=1) of the last 250 log returns.
  A market with fewer than 60 returns, or zero volatility, is held flat.
* Only log returns are used, never price levels (prices are back-adjusted).
* Entry/exit style: a market that should stay long and is already held is kept
  untouched (None, so it drifts without being rebalanced); a new long gets 0.20;
  a market that should be flat gets 0. If nothing changes, return None.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 250
MIN_RETURNS = 60
ANNUAL = 252.0
DRIFT_MULT = 0.5
Q = 1.0 / 252.0
LLR_CLIP = 20.0
BUY_P = 0.80
SELL_P = 0.40
SLICE = 0.20


def _final_state(returns: np.ndarray) -> bool:
    """Run the Bayesian filter with hysteresis; True if long at the end."""
    if len(returns) < MIN_RETURNS:
        return False
    recent = returns[-VOL_WINDOW:]
    sigma = float(np.std(recent, ddof=1)) * math.sqrt(ANNUAL)
    if not math.isfinite(sigma) or sigma <= 0.0:
        return False
    mu1 = DRIFT_MULT * sigma
    mu0 = -DRIFT_MULT * sigma
    coef = (mu1 - mu0) / (sigma ** 2)
    p = 0.5
    long = False
    for r in returns:
        p_pred = p * (1.0 - Q) + (1.0 - p) * Q
        llr = min(max(coef * float(r), -LLR_CLIP), LLR_CLIP)
        e = math.exp(llr)
        p = p_pred * e / (p_pred * e + (1.0 - p_pred))
        if not long and p > BUY_P:
            long = True
        elif long and p < SELL_P:
            long = False
    return long


class Strategy(BaseStrategy):
    universe = ["ZN=F", "GC=F", "CL=F", "6E=F", "ES=F"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            px = prices[t].dropna()
            px = px[px > 0]
            rets = np.diff(np.log(px.to_numpy(dtype=float)))
            rets = rets[np.isfinite(rets)]
            want_long = _final_state(rets)
            held = ctx.holdings.get(t, 0.0) > 0.0
            if want_long and held:
                out[t] = None
            elif want_long:
                out[t] = SLICE
                changed = True
            else:
                out[t] = 0.0
                if t in ctx.holdings:
                    changed = True
        return out if changed else None

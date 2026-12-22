"""Term-structure (roll-yield) forecast timing of Treasury futures.

Paper: Gargano, A., Pettenuzzo, D. and Timmermann, A. (2017), "Bond Return
Predictability: Economic Value and Links to the Macroeconomy", Management
Science. doi:10.1287/mnsc.2017.2829

Rules (meta.json "rules"):
1. Decide on the last session of each month for ZT=F, ZF=F, ZN=F and ZB=F,
   each separately.
2. Forecast: read each future's annualised roll yield r (front against next
   contract, positive = backwardation) on the decision date. Expected annual
   excess return mu = 0.5 * r (50% shrinkage toward zero to limit estimation
   error).
3. Variance: sample variance of daily returns of the back-adjusted futures
   series over the last 250 sessions, times 252, giving annual variance v.
   If fewer than 120 sessions are available, hold zero.
4. Raw weight = mu / (gamma * v) with gamma = 10, capped to [-1, 1] per future.
5. If the sum of absolute weights exceeds 2, scale all weights down
   proportionally.
6. Hold the weights until the next month-end. Cash earns nothing. Positions
   should flip short when the roll yield is negative, and the strategy is
   expected to be flat or small when roll yields are near zero.

Implementation notes
* The roll yield is ``ctx.carry[ticker]``, which the engine already supplies as
  an annualised fraction (0.05 = 5% a year), so no unit conversion is applied.
  A future missing from ``ctx.carry`` (or with a NaN/inf value) gets weight 0.
* Daily returns are ratios of consecutive back-adjusted settlement prices
  (pct_change); the variance is the sample variance (ddof=1) of the last 250
  returns, times 252. "Sessions available" is read as the number of valid daily
  returns in that window; fewer than 120 means weight 0. A zero or invalid
  variance also gives weight 0.
* lookback = 260 rows, enough for 250 daily returns.
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the data then available.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SHRINK = 0.5
GAMMA = 10.0
VAR_WINDOW = 250
MIN_SESSIONS = 120
ANNUAL = 252.0
CAP = 1.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["ZT=F", "ZF=F", "ZN=F", "ZB=F"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rets = prices.pct_change().iloc[-VAR_WINDOW:]
        out: dict[str, float] = {}
        for t in self.universe:
            out[t] = 0.0
            r = ctx.carry.get(t)
            if r is None or not math.isfinite(float(r)) or t not in rets.columns:
                continue
            series = rets[t].dropna()
            if len(series) < MIN_SESSIONS:
                continue
            v = float(series.var(ddof=1)) * ANNUAL
            if not math.isfinite(v) or v <= 0.0:
                continue
            mu = SHRINK * float(r)
            w = mu / (GAMMA * v)
            out[t] = float(max(-CAP, min(CAP, w)))
        gross = sum(abs(w) for w in out.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            out = {t: float(w * scale) for t, w in out.items()}
        return out

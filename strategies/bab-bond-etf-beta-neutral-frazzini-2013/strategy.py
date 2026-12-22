"""Betting Against Beta in bond ETFs (beta-neutral SHY/IEF vs TLT/LQD).

Paper: Frazzini, A. and Pedersen, L. H. (2013), "Betting against beta",
Journal of Financial Economics 111(1), 1-25. doi:10.1016/j.jfineco.2013.10.005

Rules (meta.json "rules"):
1. Universe: SHY, IEF, TLT, LQD are traded. AGG is a signal-only bond-market
   proxy and always has weight 0.
2. At each month-end, compute daily simple returns over the last 252 sessions
   for the four ETFs and AGG.
3. For each ETF, estimate raw beta = cov(ETF return, AGG return) / var(AGG
   return). Shrink it: beta = 0.6*raw + 0.4*1.0 (Vasicek-style shrinkage, with
   1.0 as the prior).
4. Rank the four ETFs by shrunk beta. The two lowest-beta ETFs form the long
   leg and the two highest-beta ETFs form the short leg.
5. Let bL be the mean beta of the long leg and bH the mean beta of the short
   leg. Set the long leg's total weight L = 2*bH/(bL+bH) and the short leg's
   total weight S = 2*bL/(bL+bH). Then L*bL = S*bH (beta-neutral) and L+S = 2.
6. Split L equally between the two long ETFs (positive weights) and S equally
   between the two short ETFs (negative weights).
7. If any shrunk beta is at or below 0.05, floor it at 0.05 to avoid division
   problems.
8. Hold until the next month-end rebalance, then recompute.

Implementation notes
* 252 daily returns need 253 closes; with fewer rows in the window (or a zero
  AGG variance) the strategy returns None and trades nothing.
* Covariance and variance both use the sample (ddof=1) estimator, so the
  normalisation cancels in the beta.
* The 0.05 floor (rule 7) is applied to each shrunk beta right after shrinkage,
  before ranking; flooring is monotone so it cannot change the ranking except
  by creating ties. Ties in beta are broken by ticker name, deterministically.
* Gross exposure is 2 by construction; a guard rescales by a floating-point
  hair if rounding pushes it above the engine's cap of 2.
* The engine's forced first decision is not a month-end; the latest 252
  returns are used there just the same.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = ["SHY", "IEF", "TLT", "LQD"]
MARKET = "AGG"
WINDOW = 252
SHRINK = 0.6
PRIOR = 1.0
BETA_FLOOR = 0.05
GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SHY", "IEF", "TLT", "LQD", "AGG"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < WINDOW + 1:
            return None
        rets = prices[self.universe].pct_change().iloc[-WINDOW:]
        if rets.isna().any().any():
            return None

        mkt = rets[MARKET]
        var_m = float(mkt.var(ddof=1))
        if not math.isfinite(var_m) or var_m <= 0.0:
            return None

        betas: dict[str, float] = {}
        for t in TRADED:
            raw = float(rets[t].cov(mkt, ddof=1)) / var_m
            if not math.isfinite(raw):
                return None
            betas[t] = max(SHRINK * raw + (1.0 - SHRINK) * PRIOR, BETA_FLOOR)

        ranked = sorted(TRADED, key=lambda t: (betas[t], t))
        longs, shorts = ranked[:2], ranked[2:]
        b_l = (betas[longs[0]] + betas[longs[1]]) / 2.0
        b_h = (betas[shorts[0]] + betas[shorts[1]]) / 2.0

        total_l = GROSS * b_h / (b_l + b_h)
        total_s = GROSS * b_l / (b_l + b_h)

        out: dict[str, float] = {MARKET: 0.0}
        for t in longs:
            out[t] = float(total_l / 2.0)
        for t in shorts:
            out[t] = float(-total_s / 2.0)

        gross = sum(abs(w) for w in out.values())
        if gross > GROSS:
            scale = GROSS / gross * (1.0 - 1e-12)
            out = {t: float(w * scale) for t, w in out.items()}
        return out

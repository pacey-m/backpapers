"""Regime-probability trend rule on multi-asset futures.

Paper: Dai, M., Zhang, Q. and Zhu, Q. J. (2010), "Trend Following Trading under
a Regime Switching Model", SIAM Journal on Financial Mathematics 1(1), 780-810.
doi:10.1137/090770552

Rules (meta.json "rules"):
1. Universe: ES=F, ZN=F, GC=F, CL=F, 6E=F. Each is handled separately with a
   weight of 0.2 when long and 0 when flat. Total gross exposure is at most 1.0.
2. Each day, for each future, take the daily simple returns over the last 500
   sessions of history available.
3. Model returns with two states: bull with mean mu_b and bear with mean mu_r.
   Both states share the same volatility sigma. sigma is the standard deviation
   of all returns in the window; mu_b = +0.06*sigma and mu_r = -0.06*sigma per
   day. Fixed means avoid fitting.
4. Switching: the daily probability of staying in the current state is 0.99
   (switch probability 0.01 per day, symmetric).
5. Filtering: start the window with p = 0.5 for bull. For each return r in time
   order: prior = p*0.99 + (1-p)*0.01;
   likelihood_bull = exp(-(r-mu_b)^2/(2 sigma^2));
   likelihood_bear = exp(-(r-mu_r)^2/(2 sigma^2));
   p = prior*likelihood_bull / (prior*likelihood_bull + (1-prior)*likelihood_bear).
6. Hysteresis: if currently flat and p > 0.70, enter long. If currently long and
   p < 0.30, exit to flat. Otherwise keep the position. Start flat.
7. Decision is made on each day's close and fills at the next session's close.
   Long only, no shorts. Cash earns nothing.

Implementation notes
* The filter is recomputed from scratch each day over the window (p = 0.5 at
  the window's first return), as rule 5 states.
* The Bayes update is done in log-odds form: logit(p) = logit(prior) +
  ((r-mu_r)^2 - (r-mu_b)^2) / (2 sigma^2). This is algebraically identical to
  rule 5 but cannot underflow to 0/0 on very large returns.
* sigma uses the sample standard deviation (pandas default, ddof=1).
* Per the extraction notes, with fewer than 100 returns of history the future is
  kept flat. If sigma is zero or undefined there is no signal and the position
  is kept.
* The current position is read from ctx.holdings (long = positive weight). A
  held position is kept untouched (value None) and drifts with its price; only
  entries (0.2) and exits (0.0) trade. When nothing changes, None is returned.
* Back-adjusted futures prices: only returns are used, so roll adjustments do
  not affect the signal.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500          # daily returns in the filter window
MIN_RETURNS = 100     # fewer returns than this: stay flat
MEAN_SCALE = 0.06     # mu_b = +0.06*sigma, mu_r = -0.06*sigma
STAY_PROB = 0.99
P_START = 0.5
ENTER_P = 0.70
EXIT_P = 0.30
WEIGHT = 0.2


def _bull_probability(returns: np.ndarray, sigma: float) -> float:
    mu_b = MEAN_SCALE * sigma
    mu_r = -MEAN_SCALE * sigma
    denom = 2.0 * sigma * sigma
    log_lr = ((returns - mu_r) ** 2 - (returns - mu_b) ** 2) / denom
    p = P_START
    for llr in log_lr:
        prior = p * STAY_PROB + (1.0 - p) * (1.0 - STAY_PROB)
        z = math.log(prior / (1.0 - prior)) + float(llr)
        if z >= 0.0:
            p = 1.0 / (1.0 + math.exp(-z))
        else:
            ez = math.exp(z)
            p = ez / (1.0 + ez)
    return p


class Strategy(BaseStrategy):
    universe = ["ES=F", "ZN=F", "GC=F", "CL=F", "6E=F"]
    rebalance = "D"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            held = ctx.holdings.get(t, 0.0) > 0.0
            rets = prices[t].pct_change().dropna().iloc[-WINDOW:]
            target: float | None = None
            if len(rets) < MIN_RETURNS:
                if held:
                    target = 0.0
            else:
                sigma = float(rets.std())
                if math.isfinite(sigma) and sigma > 0.0:
                    p = _bull_probability(rets.to_numpy(dtype=float), sigma)
                    if not held and p > ENTER_P:
                        target = WEIGHT
                    elif held and p < EXIT_P:
                        target = 0.0
            if target is not None:
                changed = True
            out[t] = target
        if not changed:
            return None
        return out

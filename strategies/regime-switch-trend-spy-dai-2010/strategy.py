"""Trend following on the filtered bull-market probability (regime switching).

Paper: Dai, M., Zhang, Q. and Zhu, Q. J. (2010), "Trend Following Trading under
a Regime Switching Model", SIAM Journal on Financial Mathematics 1(1).
doi:10.1137/090770552

Rules (meta.json "rules"):
1. Compute daily log returns r_t of SPY from the available history (about 700
   sessions up to the decision date).
2. Run a two-state discrete Bayesian filter from the start of the window with
   initial bull probability 0.5. Bull drift is +20% a year and bear drift is
   -20% a year (daily mu = annual/252). Both states share the same daily
   volatility sigma, set to the standard deviation of the last 60 daily returns
   at each date (use the history available at that date).
3. Transition step each day: p_prior = p*(1-1/252) + (1-p)*(1/126). The
   bull-to-bear switch rate is about once a year and bear-to-bull about twice
   a year.
4. Update step: with Gaussian likelihoods L_bull = N(r; mu_bull, sigma^2) and
   L_bear = N(r; mu_bear, sigma^2), set
   p = p_prior*L_bull / (p_prior*L_bull + (1-p_prior)*L_bear).
   Clip p to [0.001, 0.999].
5. Position rule on each session (rebalance D): if flat and p > 0.70, go long
   SPY with weight 1.0. If long and p < 0.30, move to cash (weight 0).
   Otherwise keep the current position (no change). Never short.
6. Cash earns nothing.

Implementation notes
* The filter is recomputed from the first row of the window on every call, so
  the output depends only on the input (deterministic, no state).
* sigma at date t is the sample standard deviation of the returns up to and
  including r_t (all known at the close of t), over the last 60 returns, or
  over all available returns once at least 20 exist (per the extraction
  notes). The filter starts (p = 0.5) on the first date with 20 returns;
  earlier returns are used only for sigma.
* The posterior is computed in log-likelihood-ratio form for numerical
  stability; it is algebraically identical to rule 4. A date with sigma = 0
  skips the update (transition step only).
* The position (flat or long) is read from ctx.holdings; the initial position
  is flat. Signals use daily closes only.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
MU_BULL = 0.20 / 252.0
MU_BEAR = -0.20 / 252.0
VOL_WINDOW = 60
VOL_MIN_OBS = 20
P_BULL_TO_BEAR = 1.0 / 252.0
P_BEAR_TO_BULL = 1.0 / 126.0
P_INIT = 0.5
P_MIN, P_MAX = 0.001, 0.999
ENTER_ABOVE = 0.70
EXIT_BELOW = 0.30


def _bull_probability(close: pd.Series) -> float | None:
    """Filtered bull probability at the last date, or None without enough data."""
    rets = np.log(close.dropna()).diff().dropna()
    sigma = rets.rolling(VOL_WINDOW, min_periods=VOL_MIN_OBS).std()
    r = rets.to_numpy(dtype=float)
    s = sigma.to_numpy(dtype=float)
    p = None
    for i in range(len(r)):
        if not np.isfinite(s[i]):
            continue
        if p is None:
            p = P_INIT
        prior = p * (1.0 - P_BULL_TO_BEAR) + (1.0 - p) * P_BEAR_TO_BULL
        if s[i] > 0.0:
            # log(L_bull / L_bear) for Gaussians with a common variance
            llr = ((r[i] - MU_BEAR) ** 2 - (r[i] - MU_BULL) ** 2) / (2.0 * s[i] ** 2)
            log_odds = math.log(prior / (1.0 - prior)) + llr
            if log_odds >= 0.0:
                post = 1.0 / (1.0 + math.exp(-log_odds))
            else:
                e = math.exp(log_odds)
                post = e / (1.0 + e)
        else:
            post = prior
        p = min(max(post, P_MIN), P_MAX)
    return p


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        p = _bull_probability(prices[TICKER])
        if p is None:
            return None
        is_long = ctx.holdings.get(TICKER, 0.0) > 0.0
        if not is_long and p > ENTER_ABOVE:
            return {TICKER: 1.0}
        if is_long and p < EXIT_BELOW:
            return {TICKER: 0.0}
        return None

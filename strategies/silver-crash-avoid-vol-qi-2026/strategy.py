"""Silver crash-risk avoidance with a volatility percentile gate.

Paper: Qi, Y. (2026), "Flash crash early warning in the silver spot market: a
GARCH-EVT-ML framework with SHAP interpretability", Applied Economics Letters.
doi:10.1080/13504851.2026.2774388

Rules (meta.json "rules"):
1. Each session, compute SLV daily log returns from adjusted closes.
2. Compute an EWMA conditional volatility with decay 0.94 as
   sigma2_t = 0.94*sigma2_{t-1} + 0.06*r_t^2. Seed it with the variance of the
   first 20 returns.
3. Compute the percentile rank of today's EWMA volatility within its own last
   500 sessions, using the available history if shorter but at least 250
   sessions.
4. If the rank is above 85%, the target weight is 0 (cash). Otherwise the
   target weight is 1.0 (long SLV).
5. Decide at each daily close. Trades fill at the next session's close under
   the engine's standard timing. Expect to be out of the market about 15% of
   the time.

Implementation notes
* The EWMA is rebuilt from the start of the ``prices`` window on every call (no
  state is kept). It is seeded at the 20th return with the population variance
  (ddof=0) of the first 20 log returns, then updated with each later return.
  With lookback = 700 the seed is about 180 sessions older than the start of
  the 500-session ranking window, so its effect has decayed away
  (0.94^180 is about 1.5e-5).
* Percentile rank = share of the last (up to) 500 EWMA values, today's
  included, that are less than or equal to today's value. Ranking the
  variance gives the same rank as ranking the volatility (its square root).
* Fewer than 250 EWMA values: no position (weight 0).
* The rule sets a target state (long or cash). When the current position
  already matches it, the strategy returns None so a long position is held
  without being rebalanced back to exactly 100% every day (no daily churn).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SLV"
DECAY = 0.94
SEED_RETURNS = 20
RANK_WINDOW = 500
MIN_HISTORY = 250
RANK_THRESHOLD = 0.85
LONG_WEIGHT = 1.0


def ewma_variance(returns: np.ndarray) -> np.ndarray:
    """EWMA variance series, starting at the SEED_RETURNS-th return."""
    if len(returns) < SEED_RETURNS:
        return np.array([])
    out = np.empty(len(returns) - SEED_RETURNS + 1)
    out[0] = float(np.var(returns[:SEED_RETURNS]))
    for i, r in enumerate(returns[SEED_RETURNS:], start=1):
        out[i] = DECAY * out[i - 1] + (1.0 - DECAY) * r * r
    return out


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        log_ret = np.log(prices[TICKER]).diff().dropna().to_numpy(dtype=float)
        sigma2 = ewma_variance(log_ret)

        if len(sigma2) < MIN_HISTORY:
            target = 0.0
        else:
            window = sigma2[-RANK_WINDOW:]
            rank = float((window <= window[-1]).mean())
            target = 0.0 if rank > RANK_THRESHOLD else LONG_WEIGHT

        is_long = ctx.holdings.get(TICKER, 0.0) > 0.0
        if (target > 0.0) == is_long:
            return None
        return {TICKER: float(target)}

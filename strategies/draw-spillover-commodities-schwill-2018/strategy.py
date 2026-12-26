"""Large-run spillover between paired commodity futures.

Paper: Schwill, S. (2018), "Entropy Analysis of Financial Time Series",
arXiv:1807.09423. https://arxiv.org/abs/1807.09423
(The paper proposes no trading rule; the rules below are the replication's own
construction, see meta.json "deviations".)

Rules (meta.json "rules"):
1. Markets and pairs: (GC=F, SI=F), (CL=F, BZ=F), (ZC=F, ZW=F). Within each pair
   each market acts as leader for the other, so there are six leader-to-follower
   links.
2. Every session, for each market, compute daily simple returns from its
   back-adjusted closes, using only that market's available prices up to the
   date.
3. A draw (run) is a maximal stretch of consecutive daily returns with the same
   sign. A zero return does not end a run; it belongs to the run already in
   progress. The size of a draw is the compounded return over its sessions,
   product of (1 + r) minus 1, so falls are negative and rises positive.
4. For a market on session s, take the last 500 daily returns ending at s and
   split them into draws. The last draw is the one in progress at s. The
   reference set is all the other draws except the first one in the window,
   which may be cut off by the window edge.
5. The lower threshold is the 5% quantile and the upper threshold the 95%
   quantile (linear interpolation) of the signed sizes of all reference draws,
   rises and falls pooled. At least 100 reference draws and 500 returns are
   required, otherwise there is no trigger.
6. The market triggers +1 on session s if the size of the draw in progress (from
   its first session through s) is above the upper threshold. It triggers -1 if
   the size is below the lower threshold. Otherwise it does not trigger.
7. On each decision date t, the signal for a follower is the most recent
   non-zero trigger of its leader among sessions t, t-1 and t-2. If there is
   none, the signal is 0. A position therefore lasts for 3 sessions after the
   leader's last triggering session.
8. The follower's target weight is its signal times 1/3 of NAV (long for +1,
   short for -1, flat for 0). Weights are not rescaled when fewer markets are
   active, and gross exposure is at most 2.
9. Rebalance daily to these target weights. The unused part of the capital stays
   in cash. Most markets are expected to be flat on most days.

Implementation notes
* Each market's returns are computed on its own non-missing prices, and
  "sessions t, t-1, t-2" are the leader's last three priced sessions up to the
  decision date. Each has its own 500-return window and thresholds.
* Zero returns at the very start of a window, before any non-zero return, are
  ignored.
* Comparisons with the thresholds are strict.
* A follower with no price yet gets weight 0. All six weights are returned every
  day, including zeros.
* lookback = 520 sessions covers the 503 prices needed (500 returns for each of
  three sessions) with a small margin for missing prices.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# follower -> leader
LEADERS = {
    "GC=F": "SI=F",
    "SI=F": "GC=F",
    "CL=F": "BZ=F",
    "BZ=F": "CL=F",
    "ZC=F": "ZW=F",
    "ZW=F": "ZC=F",
}
WINDOW = 500
MIN_DRAWS = 100
LOWER_QUANTILE = 0.05
UPPER_QUANTILE = 0.95
SIGNAL_SESSIONS = 3
SLICE = 1.0 / 3.0


def _trigger(window: np.ndarray) -> int:
    """+1, -1 or 0 for the draw in progress at the last return of ``window``."""
    # A zero return takes the sign of the run already in progress.
    signs = pd.Series(np.sign(window)).replace(0.0, np.nan).ffill().to_numpy()
    started = ~np.isnan(signs)
    returns = window[started]
    signs = signs[started]
    if returns.size == 0:
        return 0

    starts = np.flatnonzero(np.r_[True, signs[1:] != signs[:-1]])
    sizes = np.multiply.reduceat(1.0 + returns, starts) - 1.0

    # Leave out the first draw (possibly cut off) and the one in progress.
    reference = sizes[1:-1]
    if reference.size < MIN_DRAWS:
        return 0

    lower, upper = np.quantile(reference, [LOWER_QUANTILE, UPPER_QUANTILE])
    current = sizes[-1]
    if current > upper:
        return 1
    if current < lower:
        return -1
    return 0


def _signal(closes: pd.Series) -> int:
    """Most recent non-zero trigger over the market's last three priced sessions."""
    returns = closes.dropna().pct_change().iloc[1:].to_numpy(dtype=float)
    for back in range(SIGNAL_SESSIONS):
        end = returns.size - back
        if end < WINDOW:
            break
        trigger = _trigger(returns[end - WINDOW:end])
        if trigger != 0:
            return trigger
    return 0


class Strategy(BaseStrategy):
    universe = ["GC=F", "SI=F", "CL=F", "BZ=F", "ZC=F", "ZW=F"]
    rebalance = "D"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        signals = {ticker: _signal(prices[ticker]) for ticker in self.universe}
        target: dict[str, float] = {}
        for follower in self.universe:
            has_price = bool(prices[follower].notna().any())
            signal = signals[LEADERS[follower]] if has_price else 0
            target[follower] = float(signal * SLICE)
        return target

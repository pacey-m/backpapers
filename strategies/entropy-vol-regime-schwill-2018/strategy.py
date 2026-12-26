"""VIX entropy regime filter for US equities.

Paper: Schwill, S. (2018), "Entropy Analysis of Financial Time Series",
arXiv:1807.09423. https://arxiv.org/abs/1807.09423
(The paper proposes no trading rule; the timing rule is a derivation, see
meta.json "replication".)

Rules (meta.json "rules"):
1. Signal series: daily closes of the VIX index (^VIX) on NYSE sessions, up to
   and including the decision date. Drop sessions with no VIX value.
2. For each session, take the last N = 60 VIX closes u(1..60) and set the
   tolerance r = 0.2 times the sample standard deviation (divisor N-1) of those
   60 values.
3. Compute Phi(m) for m = 1 and m = 2. Form the N-m+1 overlapping blocks of m
   consecutive values. For each block i, C(i) is the fraction of all blocks j
   (including i itself) whose largest element-wise absolute difference from
   block i is less than or equal to r. Phi(m) is the average of ln C(i) over all
   blocks.
4. Approximate entropy of the session: ApEn = Phi(1) - Phi(2).
5. At each daily decision, take the last 252 daily ApEn values, including the
   decision date's, and compute their one-third quantile (linear
   interpolation).
6. If the decision date's ApEn is strictly above that quantile, target 100% of
   NAV in SPY. Otherwise target 0% in SPY and hold cash.
7. The VIX weight is always 0. The rule is long or flat only, and is expected to
   be out of the market about a third of the time.
8. If there is not yet enough history for 252 ApEn values (311 VIX closes), hold
   cash.

Implementation notes
* 252 rolling ApEn values of 60 closes each need 252 + 60 - 1 = 311 VIX closes.
  lookback = 330 leaves room for sessions dropped for a missing VIX value.
* All 252 windows are recomputed on every call (no state is kept), vectorised
  over windows.
* Two blocks of length 2 match (largest difference <= r) exactly when both of
  their element pairs match, so the m = 2 matches follow from the m = 1 matches.
* The target weight is returned at every daily decision.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^VIX"
ASSET = "SPY"
WINDOW = 60
TOLERANCE_MULT = 0.2
HISTORY = 252
QUANTILE = 1.0 / 3.0
MIN_CLOSES = HISTORY + WINDOW - 1


def rolling_apen(values: np.ndarray) -> np.ndarray:
    """ApEn (m = 1) of every run of WINDOW consecutive values, oldest first."""
    count = len(values) - WINDOW + 1
    windows = values[np.arange(count)[:, None] + np.arange(WINDOW)[None, :]]
    tolerance = TOLERANCE_MULT * windows.std(axis=1, ddof=1)

    distance = np.abs(windows[:, :, None] - windows[:, None, :])
    match_one = distance <= tolerance[:, None, None]
    match_two = match_one[:, :-1, :-1] & match_one[:, 1:, 1:]

    phi_one = np.log(match_one.mean(axis=2)).mean(axis=1)
    phi_two = np.log(match_two.mean(axis=2)).mean(axis=1)
    return phi_one - phi_two


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX"]
    rebalance = "D"
    lookback = 330

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        vix = prices[SIGNAL].dropna().to_numpy(dtype=float)
        if len(vix) < MIN_CLOSES:
            return {ASSET: 0.0, SIGNAL: 0.0}

        apen = rolling_apen(vix[-MIN_CLOSES:])
        threshold = np.quantile(apen, QUANTILE)
        target = 1.0 if apen[-1] > threshold else 0.0
        return {ASSET: target, SIGNAL: 0.0}

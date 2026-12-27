"""Trading repeated up/down patterns in futures.

Paper: Hughes, T. B. (2026), "A sharp memory threshold for adapting to unknown
signal strength in predictable returns", Zenodo preprint.
doi:10.5281/zenodo.25626928

Rules (meta.json "rules"):
1. Run every day, separately for each of the futures markets.
2. Take the market's daily returns up to and including the decision date, drop
   days with a return of exactly zero or a missing value, and turn each
   remaining return into a sign: +1 if positive, -1 if negative. Call them
   S_1 to S_T, S_T being the latest.
3. The memory length is m = 3. The current pattern is the ordered triple
   (S_{T-2}, S_{T-1}, S_T), one of 8 possible patterns.
4. Because an order placed today fills at the next close, the rule predicts the
   sign two sessions ahead. The training observations are the indices t (at
   most the latest 500, t <= T) for which the pattern (S_{t-4}, S_{t-3},
   S_{t-2}) exists, so there is a one-day gap between the pattern and the sign
   S_t it is paired with.
5. Let n be the number of training observations. The score U is the sum of S_t
   over the training observations whose pattern (S_{t-4}, S_{t-3}, S_{t-2})
   equals the current pattern (S_{T-2}, S_{T-1}, S_T).
6. If n is below 250, the market gets zero weight. Otherwise standardise the
   score as z = U / sqrt(n / 8), where n / 8 is the average number of visits
   per pattern, and set the signal s = max(-2, min(2, z)) / 2, which lies
   between -1 and +1.
7. Estimate each market's annualised volatility as the standard deviation of
   its last 60 daily returns times sqrt(252).
8. Set the weight to s * (0.40 / volatility) / K, where K = 22 is the number of
   markets in the list. Cap each market's absolute weight at 0.30.
9. If the sum of absolute weights exceeds 2, scale all weights down
   proportionally so it equals 2. Positive weights are long and negative weights
   are short.

Implementation notes
* Returns are price ratios of each market's back-adjusted series after dropping
  that market's missing prices. Non-finite returns are dropped too.
* Exact zero returns are removed before forming signs, but are kept in the
  60-return volatility estimate.
* "Standard deviation" is the sample standard deviation (ddof = 1).
* A market with no price on the decision date, fewer than 60 returns or zero
  volatility gets zero weight. K stays 22 when some markets are inactive.
* lookback = 700 sessions leaves room for the 504 non-zero returns that 500
  training observations need, even in markets with many unchanged settlements.
  If a window holds fewer, the observations available are used (at least 250).
* A full target is returned every day.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MEMORY = 3
N_PATTERNS = 2 ** MEMORY
GAP = 1
MAX_TRAIN = 500
MIN_TRAIN = 250
Z_CLIP = 2.0
VOL_WINDOW = 60
TARGET_VOL = 0.40
N_MARKETS = 22
MAX_WEIGHT = 0.30
MAX_GROSS = 2.0


def pattern_signal(returns: np.ndarray) -> float:
    """Signal in [-1, 1] from the signs that followed the current pattern."""
    signs = np.sign(returns[returns != 0.0])
    # Targets start at 0-based index MEMORY + GAP (index 4).
    if len(signs) - (MEMORY + GAP) < MIN_TRAIN:
        return 0.0
    up = (signs > 0).astype(int)
    # codes[k] labels the pattern signs[k], signs[k + 1], signs[k + 2].
    codes = 4 * up[:-2] + 2 * up[1:-1] + up[2:]
    current = codes[-1]
    # The target signs[j] is paired with the pattern codes[j - 4].
    patterns = codes[:-(GAP + 1)][-MAX_TRAIN:]
    targets = signs[MEMORY + GAP:][-MAX_TRAIN:]
    n_obs = len(targets)
    score = float(targets[patterns == current].sum())
    z = score / math.sqrt(n_obs / N_PATTERNS)
    return max(-Z_CLIP, min(Z_CLIP, z)) / Z_CLIP


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZT=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "RB=F",
        "HO=F", "GC=F", "SI=F", "HG=F", "ZC=F", "ZS=F", "ZW=F", "LE=F",
        "HE=F", "6E=F", "6J=F", "6B=F", "6A=F", "6C=F",
    ]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        targets = {t: self._market_weight(prices[t]) for t in self.universe}
        gross = sum(abs(w) for w in targets.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            targets = {t: w * scale for t, w in targets.items()}
        return targets

    def _market_weight(self, column: pd.Series) -> float:
        if pd.isna(column.iloc[-1]):
            return 0.0
        series = column.dropna()
        values = series.to_numpy(dtype=float)
        if len(values) <= VOL_WINDOW:
            return 0.0
        returns = values[1:] / values[:-1] - 1.0
        returns = returns[np.isfinite(returns)]
        if len(returns) < VOL_WINDOW:
            return 0.0
        vol = float(np.std(returns[-VOL_WINDOW:], ddof=1)) * math.sqrt(252.0)
        if not math.isfinite(vol) or vol <= 0.0:
            return 0.0
        signal = pattern_signal(returns)
        weight = signal * (TARGET_VOL / vol) / N_MARKETS
        return float(max(-MAX_WEIGHT, min(MAX_WEIGHT, weight)))

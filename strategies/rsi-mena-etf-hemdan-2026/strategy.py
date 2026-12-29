"""Random forest direction forecast on MENA equity markets.

Paper: Hemdan, M. M. (2026), "Testing Weak-Form Market Efficiency in MENA Equity
Markets: Evidence from Traditional Econometrics and Machine Learning
Approaches", Arado Business Journal 2(1), 171-196. doi:10.64190/abj.2026.82

Rules (meta.json "rules"):
1. Use month-end closing prices of each of the five ETFs and compute simple
   monthly returns r(t) = P(t)/P(t-1) - 1. Each ETF is modelled on its own, with
   no pooling across markets.
2. For each month-end t, build three features from data known at t: Lag1 = r(t),
   Lag2 = r(t-1), and MA5 = the simple average of the five returns r(t-4) to
   r(t) (applying the average to returns rather than prices is our choice).
3. The target for month-end t is the direction of the following month: class 1
   if r(t+1) > 0, otherwise class 0.
4. At each month-end T, fit a new random forest classifier for each ETF on all
   samples in the available history whose next-month return is already known
   (t up to T-1). This rolling monthly refit replaces the paper's single 80/20
   train/test split (our choice). Require at least 18 training samples (our
   choice).
5. Forest settings (our choice, the common library defaults): 100 trees, each
   grown on a bootstrap sample of the training set; Gini splits; one randomly
   drawn feature considered at each split; trees grown until leaves are pure or
   cannot be split; fixed random seed 42. The forest's probability of class 1 is
   the average across trees of the class-1 share in the leaf reached.
6. Predict from the features at month-end T. If the probability of an up month
   is above 0.5, give that ETF a weight of +20% until the next month-end.
   Otherwise, or if the ETF has too few samples, leave its 20% slice in cash,
   with no short positions (our choice). Each slice is expected to be out of the
   market roughly a third to a half of the time.

Implementation notes
* A month's price is its last close in the window; months without a price for an
  ETF are dropped for that ETF. Slices in cash are not redistributed.
* The engine's one forced initial decision is not a month-end. There the
  unfinished month is dropped, so the forecast is the one made at the last
  completed month-end.
* "Available history" is the engine window: lookback = 700 sessions, about 33
  month-ends, or about 27 training samples.
* numpy's random module is not allowed by the engine, so the seed-42 draws come
  from a small SplitMix64 generator. A fresh one is seeded for each ETF at each
  decision date, so results do not depend on call order.
* Each tree is grown only along the branch that the month-T features follow. The
  other branches cannot affect the leaf reached, so the forecast is that of a
  fully grown tree (the random draws are independent across nodes).
* Candidate thresholds are midpoints between consecutive distinct values of the
  drawn feature. If that feature is constant in a node, the others are tried in
  random order before making a leaf. Tied splits take the lowest threshold.
* A probability of exactly 0.5 means cash.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.20
MA_WINDOW = 5
MIN_SAMPLES = 18
N_TREES = 100
SEED = 42
THRESHOLD = 0.5
MASK_64 = (1 << 64) - 1


class _SplitMix64:
    """Deterministic pseudo-random integers from a fixed seed."""

    def __init__(self, seed: int) -> None:
        self.state = seed

    def below(self, n: int) -> int:
        """An integer from 0 to n - 1."""
        self.state = (self.state + 0x9E3779B97F4A7C15) & MASK_64
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK_64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK_64
        return (z ^ (z >> 31)) % n


def _tree_probability(x: np.ndarray, y: np.ndarray, x_new: np.ndarray, rng: _SplitMix64) -> float:
    """Class-1 share in the leaf that ``x_new`` reaches in one bootstrapped CART tree."""
    n = len(y)
    sample = np.array([rng.below(n) for _ in range(n)])
    x, y = x[sample], y[sample]

    while y.min() != y.max():
        candidates = list(range(x.shape[1]))
        feature = None
        while candidates:
            drawn = candidates.pop(rng.below(len(candidates)))
            if x[:, drawn].min() != x[:, drawn].max():
                feature = drawn
                break
        if feature is None:
            break  # no feature can split this node

        column = x[:, feature]
        order = np.argsort(column, kind="stable")
        values = column[order]
        ones = np.cumsum(y[order])
        cuts = np.nonzero(values[1:] > values[:-1])[0]

        n_left = cuts + 1.0
        n_right = len(y) - n_left
        ones_left = ones[cuts]
        ones_right = ones[-1] - ones_left
        # Proportional to the size-weighted Gini impurity of the two children.
        impurity = (ones_left * (n_left - ones_left) / n_left
                    + ones_right * (n_right - ones_right) / n_right)
        cut = cuts[int(np.argmin(impurity))]

        threshold = 0.5 * (values[cut] + values[cut + 1])
        if threshold >= values[cut + 1]:  # rounding between adjacent floats
            threshold = values[cut]

        keep = column <= threshold if x_new[feature] <= threshold else column > threshold
        x, y = x[keep], y[keep]

    return float(y.mean())


def _up_probability(closes: np.ndarray) -> float | None:
    """Forest probability of an up month after the last month-end, or None if too few samples."""
    returns = closes[1:] / closes[:-1] - 1.0
    # Samples with full features and a known next month: len(returns) - MA_WINDOW.
    if len(returns) - MA_WINDOW < MIN_SAMPLES:
        return None

    features = np.array([
        [returns[t], returns[t - 1], returns[t - MA_WINDOW + 1:t + 1].mean()]
        for t in range(MA_WINDOW - 1, len(returns))
    ])
    train_x = features[:-1]
    train_y = (returns[MA_WINDOW:] > 0.0).astype(float)
    current_x = features[-1]

    rng = _SplitMix64(SEED)
    total = sum(_tree_probability(train_x, train_y, current_x, rng) for _ in range(N_TREES))
    return total / N_TREES


class Strategy(BaseStrategy):
    universe = ["EIS", "KSA", "KWT", "QAT", "UAE"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if not ctx.is_month_end:
            month_end = month_end.iloc[:-1]

        target: dict[str, float] = {}
        for ticker in self.universe:
            closes = month_end[ticker].dropna().to_numpy(dtype=float)
            probability = _up_probability(closes)
            is_up = probability is not None and probability > THRESHOLD
            target[ticker] = SLICE if is_up else 0.0
        return target

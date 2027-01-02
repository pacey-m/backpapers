"""Random forest monthly direction forecast on MENA country ETFs.

Paper: Hemdan, M. M. (2026), "Testing Weak-Form Market Efficiency in MENA Equity
Markets: Evidence from Traditional Econometrics and Machine Learning
Approaches", ARADO Business Journal 2(1), 171-196. doi:10.64190/abj.2026.82
The paper tests no trading rule; the rule below is the library's.

Rules (meta.json "rules"):
1. Universe: EIS, KSA, KWT, QAT and UAE. Each ETF has its own separately trained
   model and its own fixed slice of 20% of NAV (equal slices are our choice).
2. At the last session of each month, take the adjusted month-end closes of each
   ETF (the last close of every calendar month since its first available price,
   up to and including the decision date). The monthly return is the percentage
   change between consecutive month-end closes.
3. Features for month t: Lag1 = the return of month t; Lag2 = the return of month
   t-1; MA5 = the simple average of the month-end closes of months t-4 to t.
   Averaging prices rather than returns, and dating the lags this way, is our
   choice.
4. Target for month t: 1 if the return of month t+1 is above zero, otherwise 0. A
   labelled sample for month t exists only once month t+1 has closed, so no
   future data enters training.
5. Split: at each decision date, order the labelled samples in time and train on
   the oldest 80% (number rounded down); the newest 20% are left out of training,
   as the test part of the paper's split. The history is an expanding window and
   the model is refitted every month (the walk-forward refit is our choice). An
   ETF is modelled only once it has at least 24 labelled months (our choice);
   before that its slice stays in cash.
6. Model (all settings our choice, the usual library defaults): a random forest of
   100 classification trees, each grown on a bootstrap sample of the training
   rows with replacement and of the same size; Gini impurity; one randomly drawn
   feature tried at each split; trees grown until leaves are pure or cannot be
   split; fixed random seed 42. The probability of a rise is the average over
   trees of the share of class 1 in the reached leaf.
7. Predict from the features of the month just ended. If the probability of a rise
   is above 0.5, hold the ETF at +20% of NAV for the next month; otherwise that
   20% stays in cash. No short positions, stops or filters (long or cash is our
   choice). Each slice is expected to be in cash a substantial part of the time,
   roughly a third or more (our expectation).

Implementation notes
* History: expanding = True. The engine's history begins on the first session on
  which all five ETFs are priced (KWT's listing), so the month-end closes of the
  other four also begin there, not at their own first price.
* The first decision needs 29 completed month-ends (24 labelled months plus the
  five closes of the first feature row): lookback = 610 sessions.
* On a decision date that is not a month-end (the engine's forced first decision)
  the unfinished month is dropped, so the last completed month is used.
* Randomness: a SplitMix64 generator seeded with 42, started afresh for each ETF
  at each decision date, so results do not depend on call order.
* At each split the three features are visited in random order and the first one
  that varies within the node is used. The cut is the midpoint between
  consecutive distinct values with the lowest weighted Gini (lowest cut on ties).
  A split with no impurity gain is allowed.
* Each tree is grown only along the branch that the prediction row follows; the
  other branches cannot affect its forecast.
* A probability of exactly 0.5 means cash. Empty slices are not redistributed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICE = 0.20
MA_MONTHS = 5
MIN_LABELLED = 24
TRAIN_NUM, TRAIN_DEN = 4, 5  # oldest 80%, rounded down
TREES = 100
SEED = 42
TOLERANCE = 1e-12
MASK_64 = (1 << 64) - 1


class _SplitMix64:
    """Small deterministic pseudo-random generator."""

    def __init__(self, seed: int) -> None:
        self.state = seed

    def below(self, k: int) -> int:
        """An integer from 0 to k - 1."""
        self.state = (self.state + 0x9E3779B97F4A7C15) & MASK_64
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK_64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK_64
        return ((z ^ (z >> 31)) * k) >> 64


def _best_split(values: np.ndarray, labels: np.ndarray) -> tuple[float, float]:
    """The two neighbouring values around the cut with the lowest weighted Gini."""
    order = np.argsort(values, kind="stable")
    ranked = values[order]
    ones = np.cumsum(labels[order])
    cuts = np.flatnonzero(ranked[1:] > ranked[:-1])  # last row of the left child
    n_left = cuts + 1
    n_right = len(ranked) - n_left
    k_left = ones[cuts]
    k_right = ones[-1] - k_left
    # Proportional to n_left * Gini_left + n_right * Gini_right.
    impurity = k_left * (n_left - k_left) / n_left + k_right * (n_right - k_right) / n_right
    best = cuts[np.flatnonzero(impurity <= impurity.min() + TOLERANCE)[0]]
    return float(ranked[best]), float(ranked[best + 1])


def _tree_probability(x: np.ndarray, y: np.ndarray, x_new: np.ndarray,
                      rows: np.ndarray, rng: _SplitMix64) -> float:
    """Share of class 1 in the leaf that ``x_new`` reaches."""
    while True:
        labels = y[rows]
        share = float(labels.mean())
        if share == 0.0 or share == 1.0:
            return share
        features = list(range(x.shape[1]))
        for i in range(len(features) - 1, 0, -1):
            j = rng.below(i + 1)
            features[i], features[j] = features[j], features[i]
        for feature in features:
            values = x[rows, feature]
            if values.min() < values.max():
                break
        else:
            return share
        lower, upper = _best_split(values, labels)
        goes_left = x_new[feature] <= (lower + upper) / 2.0
        rows = rows[values <= lower] if goes_left else rows[values > lower]


def _forest_probability(x: np.ndarray, y: np.ndarray, x_new: np.ndarray) -> float:
    rng = _SplitMix64(SEED)
    n = len(y)
    total = 0.0
    for _ in range(TREES):
        bootstrap = np.array([rng.below(n) for _ in range(n)])
        total += _tree_probability(x, y, x_new, bootstrap, rng)
    return total / TREES


def _rise_predicted(closes: np.ndarray) -> bool:
    """Fit on one ETF's completed month-end closes and forecast the next month."""
    labelled = len(closes) - MA_MONTHS
    if labelled < MIN_LABELLED:
        return False
    returns = closes[1:] / closes[:-1] - 1.0  # returns[i] is the return of month i + 1
    average = np.convolve(closes, np.ones(MA_MONTHS) / MA_MONTHS, mode="valid")
    # One row per month from the fifth on: Lag1, Lag2, MA5.
    features = np.column_stack([returns[MA_MONTHS - 2:], returns[MA_MONTHS - 3:-1], average])
    target = (returns[MA_MONTHS - 1:] > 0.0).astype(int)
    train = labelled * TRAIN_NUM // TRAIN_DEN
    probability = _forest_probability(features[:train], target[:train], features[-1])
    return probability > 0.5 + TOLERANCE


class Strategy(BaseStrategy):
    universe = ["EIS", "KSA", "KWT", "QAT", "UAE"]
    rebalance = "M"
    lookback = 610
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if not ctx.is_month_end:
            month_end = month_end.iloc[:-1]
        return {
            ticker: SLICE if _rise_predicted(month_end[ticker].dropna().to_numpy(dtype=float)) else 0.0
            for ticker in self.universe
        }

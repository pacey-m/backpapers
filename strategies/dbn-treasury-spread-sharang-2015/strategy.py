"""Deep belief network forecast of the 5-year vs 10-year Treasury futures spread.

Paper: Sharang, A. and Rao, C. (2015), "Using machine learning for medium
frequency derivative portfolio trading", arXiv:1512.06228.
https://arxiv.org/abs/1512.06228

Rules (meta.json "rules"):
1. Instruments are the 5-year (ZF=F) and 10-year (ZN=F) Treasury note futures.
   Each future's daily price is the average of that session's open and close.
2. Raw features on day t (20 in all): for each of the five sessions t-4 to t, for
   each future, the price's trend against its 5-session and its 10-session simple
   moving average, both ending on that session (inclusion of the current session
   is our choice). The trend is price divided by moving average minus 1.
3. Each feature is min-max scaled using the minimum and maximum over the training
   sample only (our choice).
4. The label of day t is +1 if the spread rises over the next 5 sessions and -1
   otherwise. The paper's spread is 0.83 times the ZF price minus 0.59 times the
   ZN price (its second principal component loadings from its training data). In
   returns, its 5-session change is 0.83 times the ZF return minus 0.59 times
   1.07 times the ZN return, where 1.07 is a fixed ratio of the ZN price to the
   ZF price (our choice).
5. The model is refitted at the start of each calendar year on all days before
   1 January whose 5-session label is already known (expanding window and yearly
   refit are our choice). The sample is split in time order, the first eight
   ninths for training and the last ninth for validation (the paper's 80 to 10
   proportion). The fitted model is used for all days of that year.
6. Feature extractor: two stacked restricted Boltzmann machines trained greedily
   on the training features. The first is Gaussian-Bernoulli with 15 hidden
   units, the second Bernoulli-Bernoulli with 20 hidden units. The 20 final
   outputs are binary, set to 1 when the unit's activation probability exceeds
   0.5 (threshold is our choice).
7. Each machine is trained by one-step contrastive divergence for 100 epochs with
   mini-batches of 100, reshuffling the training days every epoch, with learning
   rate 0.01 and a fixed random seed (one step, learning rate and seed are our
   choice).
8. Classifier: logistic regression with an intercept and a ridge penalty on the
   20 binary outputs, fitted by gradient ascent. The number of epochs, up to
   1000, is the one with the best validation accuracy (penalty 0.01, learning
   rate 0.1 and the 1000 cap are our choice). The forecast is +1 if the fitted
   probability of a rise exceeds 0.5, else -1.
9. Every session, open a new tranche in the forecast direction: +1 means long the
   spread (long ZF, short ZN) and -1 means short the spread (short ZF, long ZN).
   The paper's sentence states the reverse direction, which we read as a wording
   error.
10. The authors trade 10 ZF contracts against 8 ZN contracts. Both contracts have
    the same face value, so the money ratio is 0.8 times the ZN price divided by
    the ZF price, with that price ratio fixed at 1.07 (our choice). A full
    position across all tranches is 1.0 of NAV in ZF against 0.856 of NAV in the
    opposite direction in ZN (the overall scale is our choice).
11. Each tranche is held for 5 sessions and then closed, so five tranches
    overlap, each one fifth of the full position. With s the average of the last
    five daily forecasts (+1 or -1), the target weights are ZF = s and
    ZN = -0.856 times s.

Implementation notes
* The sample is every session since the history begins (expanding = True). A
  missing or non-positive open is replaced by the close.
* The model of year Y uses only days whose label ends before 1 January Y. With
  fewer than 500 such days there is no forecast. A missing forecast counts as 0
  in the five-day average.
* The strategy keeps no state, so each call refits the model of every calendar
  year among its last five sessions (one, or two in early January).
* Random numbers (initial weights, shuffles, hidden states) come from a
  SplitMix64 generator with a fixed seed, restarted for every fit.
* Initial RBM weights are normal with standard deviation 0.01; biases start at 0.
* CD-1 uses mini-batch mean gradients. Hidden states are sampled in the positive
  phase and probabilities are used in the negative phase. The first machine has
  unit-variance Gaussian visible units (linear reconstruction); the second has
  sigmoid reconstructions and is trained on the first one's hidden probabilities.
* Logistic regression starts at zero, uses full-batch gradient ascent on the mean
  log-likelihood minus 0.01/2 * ||w||^2 (intercept not penalised) and keeps the
  earliest epoch with the highest validation accuracy.
* lookback = 520 sessions: 500 labelled days, plus the 13 earlier sessions the
  first features need and the 5 later ones the last label needs.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ZF = "ZF=F"
ZN = "ZN=F"

# Features and labels
SMA_WINDOWS = (5, 10)
FEATURE_SESSIONS = 5
HORIZON = 5
LOADING_ZF = 0.83
LOADING_ZN = 0.59
PRICE_RATIO = 1.07          # ZN price / ZF price

# Sample
MIN_ROWS = 500
TRAIN_NINTHS = 8

# Restricted Boltzmann machines
HIDDEN_1 = 15
HIDDEN_2 = 20
RBM_EPOCHS = 100
BATCH = 100
RBM_RATE = 0.01
INIT_STD = 0.01
SEED = 0

# Logistic regression
LOGIT_EPOCHS = 1000
LOGIT_RATE = 0.1
PENALTY = 0.01

# Position
HOLD = 5
ZN_WEIGHT = 0.8 * PRICE_RATIO


def _uniforms(stream: int, count: int) -> np.ndarray:
    """``count`` uniform numbers in [0, 1) of one stream (SplitMix64, fixed seed)."""
    z = np.arange(count, dtype=np.uint64) + np.uint64((SEED << 48) + (stream << 32) + 1)
    z = z * np.uint64(0x9E3779B97F4A7C15)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    z = z ^ (z >> np.uint64(31))
    return (z >> np.uint64(11)).astype(np.float64) / 2.0 ** 53


def _normals(stream: int, count: int) -> np.ndarray:
    """Standard normal numbers by the Box-Muller transform."""
    u = _uniforms(stream, 2 * count)
    return np.sqrt(-2.0 * np.log1p(-u[:count])) * np.cos(2.0 * math.pi * u[count:])


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


def _train_rbm(data: np.ndarray, n_hidden: int, layer: int, gaussian: bool) -> tuple[np.ndarray, np.ndarray]:
    """CD-1 training; returns the weights and the hidden biases."""
    n_rows, n_visible = data.shape
    base = 1000 * layer
    w = (INIT_STD * _normals(base + 999, n_visible * n_hidden)).reshape(n_visible, n_hidden).astype(np.float32)
    a = np.zeros(n_visible, dtype=np.float32)
    b = np.zeros(n_hidden, dtype=np.float32)
    for epoch in range(RBM_EPOCHS):
        shuffled = data[np.argsort(_uniforms(base + 2 * epoch, n_rows), kind="stable")]
        draws = _uniforms(base + 2 * epoch + 1, n_rows * n_hidden).astype(np.float32).reshape(n_rows, n_hidden)
        for start in range(0, n_rows, BATCH):
            v0 = shuffled[start:start + BATCH]
            h0 = (draws[start:start + BATCH] < _sigmoid(v0 @ w + b)).astype(np.float32)
            v1 = h0 @ w.T + a
            if not gaussian:
                v1 = _sigmoid(v1)
            h1 = _sigmoid(v1 @ w + b)
            rate = RBM_RATE / len(v0)
            w += rate * (v0.T @ h0 - v1.T @ h1)
            a += rate * (v0 - v1).sum(axis=0)
            b += rate * (h0 - h1).sum(axis=0)
    return w, b


def _fit_logistic(x: np.ndarray, y: np.ndarray, x_val: np.ndarray, y_val: np.ndarray) -> tuple[np.ndarray, float]:
    """Ridge logistic regression, stopped at the best validation accuracy."""
    w = np.zeros(x.shape[1])
    c = 0.0
    best_correct = -1
    best_w, best_c = w, c
    target = y.astype(np.float64)
    for _ in range(LOGIT_EPOCHS):
        error = target - _sigmoid(x @ w + c)
        w = w + LOGIT_RATE * (x.T @ error / len(target) - PENALTY * w)
        c = c + LOGIT_RATE * float(error.mean())
        correct = int(np.count_nonzero((x_val @ w + c > 0.0) == y_val))
        if correct > best_correct:
            best_correct, best_w, best_c = correct, w, c
    return best_w, best_c


def _features(day_price: pd.DataFrame) -> np.ndarray:
    """The 20 raw features of every session (NaN until enough history)."""
    trends = [day_price / day_price.rolling(window).mean() - 1.0 for window in SMA_WINDOWS]
    columns = [trend.shift(lag).to_numpy() for lag in range(FEATURE_SESSIONS - 1, -1, -1) for trend in trends]
    return np.column_stack(columns)


def _fit(features: np.ndarray, change: np.ndarray, n_before: int) -> tuple | None:
    """Fit on the days whose label ends within the first ``n_before`` rows."""
    end = n_before - HORIZON
    if end <= 0:
        return None
    usable = np.isfinite(features[:end]).all(axis=1) & np.isfinite(change[:end])
    n_rows = int(usable.sum())
    if n_rows < MIN_ROWS:
        return None
    x = features[:end][usable]
    rise = change[:end][usable] > 0.0
    n_train = n_rows * TRAIN_NINTHS // 9

    low = x[:n_train].min(axis=0)
    span = x[:n_train].max(axis=0) - low
    span = np.where(span > 0.0, span, 1.0)
    scaled = ((x - low) / span).astype(np.float32)

    w1, b1 = _train_rbm(scaled[:n_train], HIDDEN_1, 0, True)
    w2, b2 = _train_rbm(_sigmoid(scaled[:n_train] @ w1 + b1), HIDDEN_2, 1, False)
    codes = (_sigmoid(_sigmoid(scaled @ w1 + b1) @ w2 + b2) > 0.5).astype(np.float64)
    w, c = _fit_logistic(codes[:n_train], rise[:n_train], codes[n_train:], rise[n_train:])
    return low, span, w1, b1, w2, b2, w, c


def _forecast(model: tuple, row: np.ndarray) -> float:
    """+1.0 if the fitted probability of a rise exceeds 0.5, else -1.0."""
    low, span, w1, b1, w2, b2, w, c = model
    scaled = ((row - low) / span).astype(np.float32)
    code = (_sigmoid(_sigmoid(scaled @ w1 + b1) @ w2 + b2) > 0.5).astype(np.float64)
    return 1.0 if float(code @ w) + c > 0.0 else -1.0


class Strategy(BaseStrategy):
    universe = ["ZF=F", "ZN=F"]
    rebalance = "D"
    lookback = 520
    expanding = True
    fields = ["open"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[[ZF, ZN]]
        opening = ctx.bars["open"][[ZF, ZN]]
        opening = opening.where(opening > 0.0).fillna(close)
        day_price = (opening + close) / 2.0

        features = _features(day_price)
        level = day_price.to_numpy()
        ahead = level[HORIZON:] / level[:-HORIZON] - 1.0
        change = LOADING_ZF * ahead[:, 0] - LOADING_ZN * PRICE_RATIO * ahead[:, 1]

        years = prices.index.year.to_numpy()
        n_rows = len(prices)
        models: dict[int, tuple | None] = {}   # local to this call
        total = 0.0
        for day in range(max(n_rows - HOLD, 0), n_rows):
            if not np.isfinite(features[day]).all():
                continue
            year = int(years[day])
            if year not in models:
                models[year] = _fit(features, change, int(np.count_nonzero(years < year)))
            model = models[year]
            if model is not None:
                total += _forecast(model, features[day])

        signal = total / HOLD
        return {ZF: float(signal), ZN: float(-ZN_WEIGHT * signal)}

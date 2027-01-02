"""Walk-forward LSTM-ARIMA hybrid forecast, long-short S&P 500.

Paper: Kashif, K. and Slepaczuk, R. (2024), "LSTM-ARIMA as a Hybrid Approach in
Algorithmic Investment Strategies", arXiv:2406.18206.

Rules (meta.json "rules"):
1. Trade only SPY, deciding daily. The model inputs come from the S&P 500 index
   (^GSPC close and volume) and the VIX (^VIX close), which are never traded.
2. Rolling walk-forward. Each block has 1000 training sessions, then 250
   validation sessions, then 250 test sessions. The first block starts at the
   first session of the data, and each later block starts 250 sessions after the
   previous one. All fitting and selection is done once per block, using only the
   1250 training and validation sessions, and stays frozen over its test sessions.
3. ARIMA, per block: fit ARIMA(p,1,q) with a constant for p, q from 0 to 6 on the
   1250 training and validation closes. Keep the order with the lowest AIC. The
   residual of a day is its close minus the one-step-ahead forecast. Over the test
   sessions the order and coefficients stay fixed while the forecasts use each
   newly observed close.
4. Four inputs per day: index close, VIX close, index volume, ARIMA residual.
5. A sample is the inputs over L consecutive sessions ending on day t, with the
   index close of t+1 as target. L is 7, 14 or 21. A sample belongs to training,
   validation or test by its target day; its window may reach into the preceding
   segment.
6. Min-max scale each input and the target to 0..1 with the minimum and maximum
   of the block's 1000 training sessions. Invert the target scaling on the output.
7. Network: 1 or 2 stacked LSTM layers of equal size (25, 50, 75, 100, 250 or 500
   units), sigmoid activation and sigmoid gates, dropout 0.075 after each during
   training, one tanh output neuron.
8. Training: MSE, batch 32, Adam, Nadam or Adagrad, learning rate 0.01 or 0.0001,
   at most 100 epochs, early stopping after 10 epochs without improvement of the
   validation loss. Keep the best epoch's weights. Fixed seeds.
9. Random search, per block: 20 distinct combinations from the grid.
10. Selection, per block: of the five trials with the lowest validation loss,
    compute IR** = ARC x |ARC| / (ASD x MD) of the long-short signal on the
    training and on the validation samples (before costs). Choose the smallest
    absolute difference, excluding trials whose validation IR** is zero. If all
    are excluded, take the lowest validation loss.
11. Signal: after the close of t, forecast the close of t+1. Above the index close
    of t: SPY +1. Below: SPY -1. Equal: keep the position.
12. Before the first test block the portfolio is in cash.

Implementation notes
* ``expanding = True``: block positions are counted from the first row (the first
  session of 2015). The first decision is on the last validation session of block
  1, which forecasts the first test day.
* A block's fit is memoised, keyed by the block number and its full in-sample
  data. The fit is a pure function of that key (all random numbers are seeded from
  the block and trial numbers), so the memo only saves time and never changes a
  result. Without it every daily decision would retrain 20 networks.
* Random numbers come from a seeded splitmix64 counter generator written here.
* ARIMA is estimated on first differences by conditional sum of squares
  (Hannan-Rissanen start, Levenberg-Marquardt refinement) with a Gaussian
  likelihood. All 49 orders condition on the first 6 differences, so their AICs
  use the same sample; the first 7 days of a block have residual 0. Orders whose
  solution is not stationary or not invertible are rejected. The AIC parameter
  count is p + q + 2 (constant and variance included).
* Input windows never start before the block's first session, so the first
  training target of a block is its session L.
* Keras-like defaults: Glorot-uniform input weights, orthogonal recurrent
  weights, zero biases with forget bias 1, inverted dropout (independent per time
  step), batches shuffled each epoch. Nadam follows Keras, momentum schedule
  included.
* A trial whose IR** is undefined (no drawdown or no variation) is skipped.
* Missing VIX values and missing or zero index volume are forward-filled.
"""
from __future__ import annotations

import math
from typing import NamedTuple

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# Walk-forward scheme (sessions)
TRAIN = 1000
VALIDATION = 250
TEST = 250
IN_SAMPLE = TRAIN + VALIDATION

# ARIMA
MAX_ORDER = 6          # largest p and q, and the number of differences conditioned on
LONG_AR = 20           # long autoregression for the Hannan-Rissanen start values
ARIMA_ITERATIONS = 50

# Search grid and training
UNITS = (25, 50, 75, 100, 250, 500)
LAYERS = (1, 2)
OPTIMISERS = ("adam", "nadam", "adagrad")
RATES = (0.01, 0.0001)
LENGTHS = (7, 14, 21)
N_TRIALS = 20
N_FINALISTS = 5
N_INPUTS = 4
DROPOUT = 0.075
BATCH = 32
MAX_EPOCHS = 100
PATIENCE = 10
BETA1 = 0.9
BETA2 = 0.999
EPS = 1e-7
ADAGRAD_ACCUMULATOR = 0.1
PREDICT_CHUNK = 250
SEED = 20240627


# ---------------------------------------------------------------- random numbers

_GOLDEN = np.uint64(0x9E3779B97F4A7C15)


def _mix(x: np.ndarray) -> np.ndarray:
    """splitmix64 finaliser on an unsigned 64-bit array (arithmetic wraps)."""
    x = (x ^ (x >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    x = (x ^ (x >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return x ^ (x >> np.uint64(31))


class _Rng:
    """Deterministic uniform numbers from a key of non-negative integers."""

    def __init__(self, *key: int) -> None:
        state = np.zeros(1, dtype=np.uint64)
        for part in key:
            state = _mix(state + np.uint64(part) + _GOLDEN)
        self.state = state
        self.used = 0

    def uniform(self, n: int) -> np.ndarray:
        counter = np.arange(self.used + 1, self.used + n + 1, dtype=np.uint64)
        self.used += n
        bits = _mix(self.state + counter * _GOLDEN) >> np.uint64(11)
        return bits.astype(np.float64) * 2.0 ** -53


# ---------------------------------------------------------------- ARIMA(p,1,q)

def _design(w: np.ndarray, e: np.ndarray, p: int, q: int, first: int) -> np.ndarray:
    """Regressors [1, w lags 1..p, e lags 1..q] for rows ``first`` onward."""
    n = len(w)
    columns = [np.ones(n - first)]
    columns += [w[first - i:n - i] for i in range(1, p + 1)]
    columns += [e[first - j:n - j] for j in range(1, q + 1)]
    return np.column_stack(columns)


def _errors(w: np.ndarray, coef: np.ndarray, p: int, q: int) -> np.ndarray:
    """One-step errors of the differenced series; the first MAX_ORDER stay 0."""
    u = w - coef[0]
    for i in range(1, p + 1):
        u[i:] -= coef[i] * w[:-i]
    if q == 0:
        u[:MAX_ORDER] = 0.0
        return u
    values = u.tolist()
    theta = coef[1 + p:].tolist()
    out = [0.0] * len(values)
    for t in range(MAX_ORDER, len(values)):
        value = values[t]
        for j in range(q):
            value -= theta[j] * out[t - 1 - j]
        out[t] = value
    return np.array(out)


def _max_root(first_row: np.ndarray) -> float:
    """Largest modulus of the companion matrix's eigenvalues."""
    size = len(first_row)
    if size == 0:
        return 0.0
    companion = np.eye(size, k=-1)
    companion[0] = first_row
    return float(np.max(np.abs(np.linalg.eigvals(companion))))


def _jacobian(w: np.ndarray, e: np.ndarray, coef: np.ndarray, p: int, q: int) -> np.ndarray:
    jac = np.zeros((len(w), len(coef)))
    jac[MAX_ORDER:] = -_design(w, e, p, q, MAX_ORDER)
    if q:
        reverse = coef[1 + p:][::-1]
        for t in range(MAX_ORDER, len(w)):
            jac[t] -= reverse @ jac[t - q:t]
    return jac[MAX_ORDER:]


def _fit_order(w: np.ndarray, long_errors: np.ndarray, p: int, q: int) -> tuple[np.ndarray, float]:
    """Conditional least squares for one order: (coefficients, sum of squares)."""
    first = LONG_AR + MAX_ORDER
    coef = np.linalg.lstsq(_design(w, long_errors, p, q, first), w[first:], rcond=None)[0]
    if _max_root(-coef[1 + p:]) >= 1.0:
        coef[1 + p:] = 0.0
    e = _errors(w, coef, p, q)
    sse = float(e @ e)
    damping = 1e-3
    for _ in range(ARIMA_ITERATIONS):
        jac = _jacobian(w, e, coef, p, q)
        normal = jac.T @ jac
        gradient = jac.T @ e[MAX_ORDER:]
        step = np.linalg.lstsq(normal + damping * np.diag(np.diag(normal)), -gradient, rcond=None)[0]
        candidate = coef + step
        candidate_sse = math.inf
        if _max_root(-candidate[1 + p:]) < 1.0:
            candidate_e = _errors(w, candidate, p, q)
            candidate_sse = float(candidate_e @ candidate_e)
        if candidate_sse < sse:
            converged = sse - candidate_sse <= 1e-10 * sse
            coef, e, sse = candidate, candidate_e, candidate_sse
            damping = max(damping / 10.0, 1e-9)
            if converged:
                break
        else:
            damping *= 10.0
            if damping > 1e8:
                break
    return coef, sse


def _fit_arima(closes: np.ndarray) -> tuple[int, int, np.ndarray]:
    """The (p, q, coefficients) with the lowest AIC."""
    w = np.diff(closes)
    long_errors = np.zeros(len(w))
    zeros = np.zeros(len(w))
    design = _design(w, zeros, LONG_AR, 0, LONG_AR)
    long_coef = np.linalg.lstsq(design, w[LONG_AR:], rcond=None)[0]
    long_errors[LONG_AR:] = w[LONG_AR:] - design @ long_coef

    sample = len(w) - MAX_ORDER
    best_aic, best = math.inf, (0, 0, np.array([float(w[MAX_ORDER:].mean())]))
    for p in range(MAX_ORDER + 1):
        for q in range(MAX_ORDER + 1):
            coef, sse = _fit_order(w, long_errors, p, q)
            if _max_root(coef[1:1 + p]) >= 1.0 or _max_root(-coef[1 + p:]) >= 1.0:
                continue
            aic = sample * (math.log(2.0 * math.pi * sse / sample) + 1.0) + 2.0 * (p + q + 2)
            if aic < best_aic:
                best_aic, best = aic, (p, q, coef)
    return best


def _features(raw: np.ndarray, p: int, q: int, coef: np.ndarray) -> np.ndarray:
    """Columns close, VIX, volume, ARIMA residual from (close, VIX, volume) rows."""
    residual = np.zeros(len(raw))
    residual[1:] = _errors(np.diff(raw[:, 0]), coef, p, q)
    return np.column_stack([raw, residual])


# ---------------------------------------------------------------- LSTM

def _shapes(units: int, layers: int) -> list[tuple[int, ...]]:
    shapes: list[tuple[int, ...]] = []
    inputs = N_INPUTS
    for _ in range(layers):
        shapes += [(inputs, 4 * units), (units, 4 * units), (4 * units,)]
        inputs = units
    return shapes + [(units,), (1,)]


def _views(flat: np.ndarray, shapes: list[tuple[int, ...]]) -> list[np.ndarray]:
    out, at = [], 0
    for shape in shapes:
        size = math.prod(shape)
        out.append(flat[at:at + size].reshape(shape))
        at += size
    return out


def _glorot(rng: _Rng, shape: tuple[int, ...], fan_in: int, fan_out: int) -> np.ndarray:
    limit = math.sqrt(6.0 / (fan_in + fan_out))
    return ((2.0 * rng.uniform(math.prod(shape)) - 1.0) * limit).reshape(shape)


def _orthogonal(rng: _Rng, units: int) -> np.ndarray:
    """A (units, 4 * units) matrix with orthonormal rows."""
    size = 4 * units * units
    radius = np.sqrt(-2.0 * np.log(1.0 - rng.uniform(size)))
    normal = radius * np.cos(2.0 * math.pi * rng.uniform(size))
    q, r = np.linalg.qr(normal.reshape(4 * units, units))
    return (q * np.sign(np.diag(r))).T


def _initial_parameters(units: int, layers: int, rng: _Rng) -> np.ndarray:
    shapes = _shapes(units, layers)
    params = np.zeros(sum(math.prod(s) for s in shapes), dtype=np.float32)
    views = _views(params, shapes)
    inputs = N_INPUTS
    for layer in range(layers):
        kernel, recurrent, bias = views[3 * layer:3 * layer + 3]
        kernel[:] = _glorot(rng, kernel.shape, inputs, 4 * units)
        recurrent[:] = _orthogonal(rng, units)
        bias[units:2 * units] = 1.0  # forget gate (order: input, forget, candidate, output)
        inputs = units
    views[-2][:] = _glorot(rng, (units,), units, 1)
    return params


def _sigmoid(z: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-z))


def _forward(views: list[np.ndarray], layers: int, x: np.ndarray, rng: _Rng | None = None):
    """x is (L, batch, inputs). Dropout applies only when ``rng`` is given."""
    steps, batch, _ = x.shape
    cache = []
    sequence = x
    for layer in range(layers):
        kernel, recurrent, bias = views[3 * layer:3 * layer + 3]
        units = recurrent.shape[0]
        drive = (sequence.reshape(steps * batch, -1) @ kernel + bias).reshape(steps, batch, 4 * units)
        h = np.zeros((steps + 1, batch, units), dtype=np.float32)
        c = np.zeros((steps + 1, batch, units), dtype=np.float32)
        gates = np.empty((steps, batch, 4 * units), dtype=np.float32)
        states = np.empty((steps, batch, units), dtype=np.float32)
        for s in range(steps):
            g = _sigmoid(drive[s] + h[s] @ recurrent)
            gates[s] = g
            c[s + 1] = g[:, units:2 * units] * c[s] + g[:, :units] * g[:, 2 * units:3 * units]
            states[s] = _sigmoid(c[s + 1])
            h[s + 1] = g[:, 3 * units:] * states[s]
        # the last layer passes on its final step only
        out = h[1:] if layer < layers - 1 else h[-1:]
        mask = None
        if rng is not None:
            keep = rng.uniform(out.size).reshape(out.shape) >= DROPOUT
            mask = keep.astype(np.float32) / (1.0 - DROPOUT)
            out = out * mask
        cache.append((sequence, h, c, gates, states, mask))
        sequence = out
    final = sequence[-1]
    y = np.tanh(final @ views[-2] + views[-1][0])
    return y, final, cache


def _backward(views: list[np.ndarray], grads: list[np.ndarray], layers: int,
              y: np.ndarray, target: np.ndarray, final: np.ndarray, cache: list) -> None:
    """Gradient of the mean squared error by backpropagation through time."""
    dy = (2.0 / len(y)) * (y - target) * (1.0 - y * y)
    grads[-2][:] = final.T @ dy
    grads[-1][0] = dy.sum()
    steps, batch = cache[-1][3].shape[:2]
    upstream = np.zeros((steps, batch, final.shape[1]), dtype=np.float32)
    upstream[-1] = dy[:, None] * views[-2][None, :]
    for layer in range(layers - 1, -1, -1):
        sequence, h, c, gates, states, mask = cache[layer]
        kernel, recurrent = views[3 * layer], views[3 * layer + 1]
        units = recurrent.shape[0]
        if mask is not None:
            upstream *= mask
        dz = np.empty_like(gates)
        dh_next = np.zeros((batch, units), dtype=np.float32)
        dc_next = np.zeros((batch, units), dtype=np.float32)
        for s in range(steps - 1, -1, -1):
            g = gates[s]
            i = g[:, :units]
            f = g[:, units:2 * units]
            cand = g[:, 2 * units:3 * units]
            o = g[:, 3 * units:]
            state = states[s]
            dh = upstream[s] + dh_next
            dc = dc_next + dh * o * state * (1.0 - state)
            dz[s, :, :units] = dc * cand * i * (1.0 - i)
            dz[s, :, units:2 * units] = dc * c[s] * f * (1.0 - f)
            dz[s, :, 2 * units:3 * units] = dc * i * cand * (1.0 - cand)
            dz[s, :, 3 * units:] = dh * state * o * (1.0 - o)
            dc_next = dc * f
            if s:
                dh_next = dz[s] @ recurrent.T
        flat = dz.reshape(steps * batch, 4 * units)
        grads[3 * layer][:] = sequence.reshape(steps * batch, -1).T @ flat
        grads[3 * layer + 1][:] = h[:-1].reshape(steps * batch, units).T @ flat
        grads[3 * layer + 2][:] = flat.sum(axis=0)
        if layer:
            upstream = (flat @ kernel.T).reshape(steps, batch, -1)


def _predict(views: list[np.ndarray], layers: int, x: np.ndarray) -> np.ndarray:
    chunks = [_forward(views, layers, x[:, i:i + PREDICT_CHUNK])[0]
              for i in range(0, x.shape[1], PREDICT_CHUNK)]
    return np.concatenate(chunks)


class _Optimiser:
    """Adam, Nadam or Adagrad on one flat parameter vector (Keras forms)."""

    def __init__(self, name: str, rate: float, size: int) -> None:
        self.name = name
        self.rate = rate
        self.count = 0
        self.momentum_product = 1.0
        self.m = np.zeros(size, dtype=np.float32)
        start = ADAGRAD_ACCUMULATOR if name == "adagrad" else 0.0
        self.v = np.full(size, start, dtype=np.float32)

    def step(self, params: np.ndarray, grad: np.ndarray) -> None:
        self.count += 1
        t = self.count
        if self.name == "adagrad":
            self.v += grad * grad
            params -= self.rate * grad / np.sqrt(self.v + EPS)
            return
        self.m += (1.0 - BETA1) * (grad - self.m)
        self.v += (1.0 - BETA2) * (grad * grad - self.v)
        if self.name == "adam":
            rate = self.rate * math.sqrt(1.0 - BETA2 ** t) / (1.0 - BETA1 ** t)
            params -= rate * self.m / (np.sqrt(self.v) + EPS)
            return
        momentum = BETA1 * (1.0 - 0.5 * 0.96 ** t)
        following = BETA1 * (1.0 - 0.5 * 0.96 ** (t + 1))
        self.momentum_product *= momentum
        m_hat = (following / (1.0 - self.momentum_product * following)) * self.m
        m_hat += ((1.0 - momentum) / (1.0 - self.momentum_product)) * grad
        v_hat = self.v / (1.0 - BETA2 ** t)
        params -= self.rate * m_hat / (np.sqrt(v_hat) + EPS)


def _train(config: tuple, x_train: np.ndarray, y_train: np.ndarray,
           x_valid: np.ndarray, y_valid: np.ndarray, rng: _Rng) -> tuple[np.ndarray, float]:
    """Best-epoch parameters and their validation loss."""
    units, layers, name, rate, _ = config
    shapes = _shapes(units, layers)
    params = _initial_parameters(units, layers, rng)
    grad = np.zeros_like(params)
    views, grads = _views(params, shapes), _views(grad, shapes)
    optimiser = _Optimiser(name, rate, params.size)
    best, best_loss, waited = params.copy(), math.inf, 0
    samples = len(y_train)
    for _ in range(MAX_EPOCHS):
        order = np.argsort(rng.uniform(samples), kind="stable")
        for first in range(0, samples, BATCH):
            rows = order[first:first + BATCH]
            y, final, cache = _forward(views, layers, x_train[:, rows], rng)
            _backward(views, grads, layers, y, y_train[rows], final, cache)
            optimiser.step(params, grad)
        loss = float(np.mean((_predict(views, layers, x_valid) - y_valid) ** 2))
        if loss < best_loss:
            best, best_loss, waited = params.copy(), loss, 0
        else:
            waited += 1
            if waited >= PATIENCE:
                break
    return best, best_loss


# ---------------------------------------------------------------- one block

class _Model(NamedTuple):
    p: int
    q: int
    coef: np.ndarray
    low: np.ndarray
    span: np.ndarray
    config: tuple
    params: np.ndarray


def _windows(scaled: np.ndarray, days: np.ndarray, length: int) -> np.ndarray:
    """Inputs (L, samples, 4) for the target rows ``days``: rows day-L .. day-1."""
    return scaled[days[None, :] - length + np.arange(length)[:, None]]


def _information_ratio(forecast: np.ndarray, close: np.ndarray, following: np.ndarray) -> float | None:
    """IR** of the long-short signal before costs; None if undefined."""
    signal = np.sign(forecast - close)
    signal[signal == 0.0] = np.nan  # a tie keeps the previous position
    position = pd.Series(signal).ffill().fillna(0.0).to_numpy()
    returns = position * (following / close - 1.0)
    equity = np.cumprod(1.0 + returns)
    peak = np.maximum.accumulate(np.maximum(equity, 1.0))
    drawdown = float(np.max(1.0 - equity / peak))
    deviation = float(np.std(returns, ddof=1)) * math.sqrt(252.0)
    if not (drawdown > 0.0 and deviation > 0.0):
        return None
    compound = float(equity[-1]) ** (252.0 / len(returns)) - 1.0
    return compound * abs(compound) / (deviation * drawdown)


def _draw_configs(block: int) -> list[tuple]:
    grid = [(u, n, o, r, s) for u in UNITS for n in LAYERS
            for o in OPTIMISERS for r in RATES for s in LENGTHS]
    order = np.argsort(_Rng(SEED, block, 0).uniform(len(grid)), kind="stable")
    return [grid[i] for i in order[:N_TRIALS].tolist()]


def _fit_block(block: int, raw: np.ndarray) -> _Model:
    """ARIMA, random search and selection on one block's 1250 in-sample rows."""
    p, q, coef = _fit_arima(raw[:, 0])
    features = _features(raw, p, q, coef)
    low = features[:TRAIN].min(axis=0)
    span = features[:TRAIN].max(axis=0) - low
    span = np.where(span > 0.0, span, 1.0)
    scaled = ((features - low) / span).astype(np.float32)
    valid_days = np.arange(TRAIN, IN_SAMPLE)

    finalists: list[tuple] = []  # (validation loss, trial, config, parameters)
    for trial, config in enumerate(_draw_configs(block)):
        length = config[4]
        train_days = np.arange(length, TRAIN)
        params, loss = _train(
            config,
            _windows(scaled, train_days, length), scaled[train_days, 0],
            _windows(scaled, valid_days, length), scaled[valid_days, 0],
            _Rng(SEED, block, trial + 1))
        finalists.append((loss, trial, config, params))
        finalists = sorted(finalists, key=lambda item: (item[0], item[1]))[:N_FINALISTS]

    chosen, smallest_gap = finalists[0], math.inf
    for item in finalists:
        _, _, config, params = item
        units, layers, _, _, length = config
        views = _views(params, _shapes(units, layers))
        ratios = []
        for days in (np.arange(length, TRAIN), valid_days):
            output = _predict(views, layers, _windows(scaled, days, length))
            forecast = low[0] + output.astype(np.float64) * span[0]
            ratios.append(_information_ratio(forecast, raw[days - 1, 0], raw[days, 0]))
        train_ratio, valid_ratio = ratios
        if train_ratio is None or valid_ratio is None or valid_ratio == 0.0:
            continue
        gap = abs(train_ratio - valid_ratio)
        if gap < smallest_gap:
            chosen, smallest_gap = item, gap
    return _Model(p, q, coef, low, span, chosen[2], chosen[3])


def _next_close(model: _Model, raw: np.ndarray) -> float:
    """Forecast of the close after the last row of ``raw`` (rows from the block start)."""
    units, layers, _, _, length = model.config
    features = _features(raw, model.p, model.q, model.coef)
    x = ((features[-length:] - model.low) / model.span).astype(np.float32)[:, None, :]
    output = _predict(_views(model.params, _shapes(units, layers)), layers, x)
    return float(model.low[0] + float(output[0]) * model.span[0])


class Strategy(BaseStrategy):
    universe = ["SPY", "^GSPC", "^VIX"]
    rebalance = "D"
    lookback = IN_SAMPLE
    expanding = True
    fields = ["volume"]

    def __init__(self) -> None:
        # memo of block fits: a pure function of the key, see the module docstring
        self._fits: dict[tuple, _Model] = {}

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        sessions = len(prices)
        if sessions < IN_SAMPLE:
            return {"SPY": 0.0}
        # the block whose test segment holds the session being forecast (row ``sessions``)
        block = (sessions - IN_SAMPLE) // TEST
        start = block * TEST

        volume = ctx.bars["volume"]["^GSPC"]
        table = pd.DataFrame({
            "close": prices["^GSPC"],
            "vix": prices["^VIX"],
            "volume": volume.where(volume > 0),
        }).ffill().bfill()
        raw = table.to_numpy(dtype=np.float64)[start:]

        in_sample = raw[:IN_SAMPLE]
        key = (block, tuple(in_sample.ravel().tolist()))
        with np.errstate(over="ignore", under="ignore"):
            if key not in self._fits:
                self._fits[key] = _fit_block(block, in_sample.copy())
            forecast = _next_close(self._fits[key], raw)

        close = float(raw[-1, 0])
        if forecast > close:
            return {"SPY": 1.0}
        if forecast < close:
            return {"SPY": -1.0}
        return None

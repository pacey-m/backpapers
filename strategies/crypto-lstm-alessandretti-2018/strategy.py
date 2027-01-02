"""LSTM forecasts of altcoin returns measured in bitcoin.

Paper: Alessandretti, L., ElBahrawy, A., Aiello, L. M. and Baronchelli, A. (2018),
"Anticipating cryptocurrency prices using machine learning", Complexity.
doi:10.1155/2018/8983590, arXiv:1805.08550

Rules (meta.json "rules"):
1. Candidates are the listed altcoins. Each coin's price is expressed in Bitcoin
   (its USD close divided by the BTC-USD close of the same day), and its daily
   return is the percentage change of that price. Bitcoin itself is never selected.
2. On decision day t a coin is eligible if its USD trading volume on day t is above
   100,000 and its age (days since its first price) is more than 50 days. A coin
   whose price history already exists on 2017-11-09 counts as old enough.
3. Each coin has its own model. The input is a sequence of that coin's 50 most
   recent daily Bitcoin returns, oldest first, and the target is its return on the
   following day. No other information is used.
4. The model is an LSTM layer with 1 neuron, trained for 1000 epochs: a standard
   LSTM cell (forget, input and output gates with sigmoid, candidate and output
   with tanh), followed by one linear output unit with a bias; raw returns without
   scaling; mean squared error loss; full-batch Adam with learning rate 0.001,
   beta1 0.9, beta2 0.999 and epsilon 1e-8, so one update per epoch; initial
   weights drawn with a fixed random seed of 0 and biases set to zero.
5. Each coin's model is refitted from the same initial weights at the start of every
   calendar month, using only data up to the last day of the previous month. The
   training sample is the coin's most recent 365 input-target pairs, or all of them
   if there are fewer. A coin with fewer than 30 pairs has no model that month. The
   fitted model is then used for every day of the month.
6. On day t, each eligible coin with a model gets a forecast of its next-day return
   from its last 50 returns, day t included. For a given n, rank the coins by
   forecast, keep only those with a forecast above zero, take the top n and weight
   them equally. If fewer than n have a positive forecast, split the capital equally
   among those that do. If none has, the portfolio is empty. n runs from 1 to the
   number of candidate coins.
7. For every n, keep a record of the daily return in Bitcoin that the portfolio
   would have earned from one close to the next, with no costs (0 on days with an
   empty portfolio). The record starts on the first day with at least 10 eligible
   coins that have a model and grows with all history up to day t. On each day t,
   choose the n with the highest Sharpe ratio (mean divided by standard deviation of
   the record); ties go to the smaller n. Do not trade until the record holds at
   least 10 daily returns.
8. Build the day-t portfolio with the chosen n: each of the k selected coins gets
   weight +1/k and BTC-USD gets weight -1, so that the result is the portfolio's
   return measured in Bitcoin. If no coin is selected, all weights are zero.
9. Repeat every day: the whole portfolio is reset to the new target weights.

Implementation notes
* The LSTM and its backpropagation through time are written in numpy (float32). All
  coins of a month are trained together as arrays, each with its own parameters.
  The loss is the mean over each coin's own samples. The working arrays are
  allocated once per fit and overwritten in every epoch, for speed.
* Initial weights: the first nine uniform draws of numpy's RandomState(0), written
  out as constants (random number generators are not allowed here). They are mapped
  to Glorot-uniform ranges: +-sqrt(6/5) for the input and recurrent weights (one
  input, four gate units) and +-sqrt(3) for the output weight. Every coin and month
  starts from the same values.
* A training pair needs all 51 returns; gaps are not forward-filled.
* Yahoo crypto volume is already in USD, so it is not multiplied by the price.
* A record return dated s uses the selection of day s-1 and prices of day s. A
  selected coin with no return on day s is left out of that day's average. An n
  whose record has zero standard deviation is skipped. The best n is used even if
  its Sharpe ratio is negative. Equal forecasts are ranked in universe order.
* Fitted models and forecasts are memoised, only to avoid computing the same thing
  again. A stored model is reused only if its training history is identical, and
  stored forecasts are discarded if the return history differs from the one they
  were built on, so the result equals a fresh computation on the data passed in.
* Weights are shrunk by one part in a billion so that rounding cannot push the
  gross exposure above 2.
* lookback = 91 days: 50 inputs, 30 training pairs, one price for the first return
  and 10 record returns. expanding = True because the record uses all history.
"""
from __future__ import annotations

import math
from typing import ClassVar

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BENCH = "BTC-USD"
WINDOW = 50
MAX_PAIRS = 365
MIN_PAIRS = 30
EPOCHS = 1000
LEARNING_RATE = 0.001
BETA1 = 0.9
BETA2 = 0.999
EPSILON = 1e-8
MIN_VOLUME = 100_000.0
MIN_AGE_DAYS = 50
OLD_ENOUGH_DATE = "2017-11-09"
MIN_COINS = 10
MIN_RECORD = 10
SCALE = 1.0 - 1e-9

# np.random.RandomState(0).random_sample(9)
SEED_DRAWS = (0.5488135039273248, 0.7151893663724195, 0.6027633760716439,
              0.5448831829968969, 0.4236547993389047, 0.6458941130666561,
              0.4375872112626925, 0.8917730007820798, 0.9636627605010293)
CELL_LIMIT = math.sqrt(6.0 / 5.0)
OUTPUT_LIMIT = math.sqrt(3.0)
# Parameter rows: 0-3 input weights, 4-7 recurrent weights, 8-11 gate biases
# (gate order: forget, input, output, candidate), 12 output weight, 13 output bias.
N_PARAMS = 14


def initial_parameters() -> np.ndarray:
    params = np.zeros(N_PARAMS, dtype=np.float32)
    params[0:8] = [(2.0 * u - 1.0) * CELL_LIMIT for u in SEED_DRAWS[:8]]
    params[12] = (2.0 * SEED_DRAWS[8] - 1.0) * OUTPUT_LIMIT
    return params


def gradient(params: np.ndarray, x: np.ndarray, y: np.ndarray, loss_weight: np.ndarray,
             buffers: tuple[np.ndarray, ...]) -> np.ndarray:
    """Gradient of each coin's mean squared error. x: (time, coins, samples).

    ``buffers`` are work arrays that are overwritten. cell[0] and hidden[0] must be zero.
    """
    gates, cell, squashed, hidden, work, dz = buffers
    # The three sigmoid gates are computed with negated weights, which gives -z directly.
    sign = np.array([-1.0, -1.0, -1.0, 1.0], dtype=np.float32)[:, None, None]
    wx = sign * params[0:4, :, None]
    wh_signed = sign * params[4:8, :, None]
    bias = sign * params[8:12, :, None]
    wh = params[4:8, :, None]

    first_work = work[0]
    for t, x_t in enumerate(x):
        z = gates[t]
        np.multiply(wx, x_t, out=z)
        np.multiply(wh_signed, hidden[t], out=work)
        z += work
        z += bias
        sigmoid = z[:3]
        np.exp(sigmoid, out=sigmoid)
        sigmoid += 1.0
        np.reciprocal(sigmoid, out=sigmoid)
        f, i, o = sigmoid
        g = z[3]
        np.tanh(g, out=g)
        c_new = cell[t + 1]
        np.multiply(f, cell[t], out=c_new)
        np.multiply(i, g, out=first_work)
        c_new += first_work
        np.tanh(c_new, out=squashed[t])
        np.multiply(o, squashed[t], out=hidden[t + 1])

    h_last = hidden[len(x)]
    w_out, b_out = params[12][:, None], params[13][:, None]
    dy = loss_weight * (w_out * h_last + b_out - y)
    grad = np.zeros_like(params)
    grad[12] = (dy * h_last).sum(axis=1)
    grad[13] = dy.sum(axis=1)
    dh = dy * w_out
    dc = np.zeros(y.shape, dtype=np.float32)
    dz_gates = dz[:3]
    dz_f, dz_i, dz_o, dz_c = dz
    for t in range(len(x) - 1, -1, -1):
        sigmoid = gates[t, :3]
        f, i, o = sigmoid
        g = gates[t, 3]
        tc = squashed[t]

        np.multiply(tc, tc, out=first_work)
        np.subtract(1.0, first_work, out=first_work)
        first_work *= o
        first_work *= dh
        dc += first_work

        np.subtract(1.0, sigmoid, out=dz_gates)
        dz_gates *= sigmoid
        dz_f *= cell[t]
        dz_f *= dc
        dz_i *= g
        dz_i *= dc
        dz_o *= tc
        dz_o *= dh
        np.multiply(g, g, out=dz_c)
        np.subtract(1.0, dz_c, out=dz_c)
        dz_c *= i
        dz_c *= dc

        grad[0:4] += np.einsum("gcs,cs->gc", dz, x[t])
        grad[4:8] += np.einsum("gcs,cs->gc", dz, hidden[t])
        grad[8:12] += dz.sum(axis=2)
        np.multiply(dz, wh, out=work)
        np.add(work[0], work[1], out=dh)
        dh += work[2]
        dh += work[3]
        dc *= f
    return grad


def train(x: np.ndarray, y: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Full-batch Adam from the common initial weights; returns (params, coins)."""
    steps, n_coins, samples = x.shape
    params = np.repeat(initial_parameters()[:, None], n_coins, axis=1)
    first = np.zeros_like(params)
    second = np.zeros_like(params)
    loss_weight = 2.0 * mask / mask.sum(axis=1, keepdims=True)
    buffers = (
        np.empty((steps, 4, n_coins, samples), dtype=np.float32),   # gates
        np.zeros((steps + 1, n_coins, samples), dtype=np.float32),  # cell state
        np.empty((steps, n_coins, samples), dtype=np.float32),      # tanh of the cell state
        np.zeros((steps + 1, n_coins, samples), dtype=np.float32),  # hidden state
        np.empty((4, n_coins, samples), dtype=np.float32),          # scratch
        np.empty((4, n_coins, samples), dtype=np.float32),          # gate gradients
    )
    for step in range(1, EPOCHS + 1):
        grad = gradient(params, x, y, loss_weight, buffers)
        first = BETA1 * first + (1.0 - BETA1) * grad
        second = BETA2 * second + (1.0 - BETA2) * grad * grad
        mean = first / (1.0 - BETA1 ** step)
        var = second / (1.0 - BETA2 ** step)
        params = params - LEARNING_RATE * mean / (np.sqrt(var) + EPSILON)
    return params


def predict(params: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Forecasts (coins, samples) for inputs x of shape (time, coins, samples)."""
    wx, wh, bias = params[0:4, :, None], params[4:8, :, None], params[8:12, :, None]
    h = np.zeros(x.shape[1:], dtype=np.float32)
    c = np.zeros(x.shape[1:], dtype=np.float32)
    for x_t in x:
        z = wx * x_t + wh * h + bias
        f, i, o = 1.0 / (1.0 + np.exp(-z[:3]))
        c = f * c + i * np.tanh(z[3])
        h = o * np.tanh(c)
    return params[12][:, None] * h + params[13][:, None]


def fit_month(returns: np.ndarray, start: int) -> tuple[np.ndarray, np.ndarray | None]:
    """Models for the month whose first row is ``start``, using earlier rows only."""
    no_model = (np.array([], dtype=np.int64), None)
    if start <= WINDOW:
        return no_model
    history = returns[:start]
    running = np.zeros((start + 1, history.shape[1]), dtype=np.int64)
    running[1:] = np.cumsum(np.isfinite(history), axis=0)
    # Row k of ``complete`` is the pair whose target is row k + WINDOW.
    complete = (running[WINDOW + 1:] - running[:-(WINDOW + 1)]) == WINDOW + 1

    coins, targets = [], []
    for j in range(history.shape[1]):
        rows = np.flatnonzero(complete[:, j])[-MAX_PAIRS:] + WINDOW
        if len(rows) >= MIN_PAIRS:
            coins.append(j)
            targets.append(rows)
    if not coins:
        return no_model

    samples = max(len(rows) for rows in targets)
    x = np.zeros((WINDOW, len(coins), samples), dtype=np.float32)
    y = np.zeros((len(coins), samples), dtype=np.float32)
    mask = np.zeros((len(coins), samples), dtype=np.float32)
    offsets = np.arange(-WINDOW, 0)
    for k, (j, rows) in enumerate(zip(coins, targets)):
        count = len(rows)
        x[:, k, :count] = history[rows[:, None] + offsets, j].T
        y[k, :count] = history[rows, j]
        mask[k, :count] = 1.0
    return np.array(coins, dtype=np.int64), train(x, y, mask)


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD", "ADA-USD", "XLM-USD",
        "EOS-USD", "TRX-USD", "XMR-USD", "DASH-USD", "ETC-USD", "NEO-USD", "ZEC-USD",
        "DOGE-USD", "BNB-USD", "LINK-USD", "XEM-USD", "LSK-USD", "STEEM-USD", "SC-USD",
        "DCR-USD", "WAVES-USD", "QTUM-USD", "BAT-USD", "ZRX-USD", "DGB-USD", "BTS-USD",
    ]
    rebalance = "D"
    lookback = WINDOW + MIN_PAIRS + 1 + MIN_RECORD
    expanding = True
    fields = ["volume"]

    # Memo of fitted models: {first row of the month: (training history, coins, parameters)}.
    _fitted: ClassVar[dict[int, tuple[np.ndarray, np.ndarray, np.ndarray | None]]] = {}

    def __init__(self) -> None:
        # Memo of forecasts (see the module docstring).
        self._first_date: pd.Timestamp | None = None
        self._returns = np.empty((0, 0), dtype=np.float32)
        self._forecasts = np.empty((0, 0), dtype=np.float32)

    def _model(self, returns: np.ndarray, start: int) -> tuple[np.ndarray, np.ndarray | None]:
        """The month's models, trained only if this exact history has not been fitted."""
        history = returns[:start]
        stored = self._fitted.get(start)
        if stored is None or not np.array_equal(stored[0], history, equal_nan=True):
            coins, params = fit_month(returns, start)
            stored = (history.copy(), coins, params)
            self._fitted[start] = stored
        return stored[1], stored[2]

    def _forecast_history(self, returns: np.ndarray, dates: pd.DatetimeIndex) -> np.ndarray:
        """Forecast made on every day by the model in force on that day."""
        days, n_coins = returns.shape
        common = min(days, len(self._returns))
        same = (self._first_date == dates[0] and self._returns.shape[1] == n_coins
                and np.array_equal(returns[:common], self._returns[:common], equal_nan=True))
        if not same:
            self._first_date = dates[0]
            self._returns = np.empty((0, n_coins), dtype=np.float32)
            self._forecasts = np.empty((0, n_coins), dtype=np.float32)

        done = len(self._forecasts)
        if days > done:
            new = np.full((days - done, n_coins), np.nan, dtype=np.float32)
            month = (dates.year * 12 + dates.month).to_numpy()
            starts = np.flatnonzero(np.r_[True, month[1:] != month[:-1]])
            ends = np.r_[starts[1:], days]
            for start, end in zip(starts.tolist(), ends.tolist()):
                if end <= done:
                    continue
                coins, params = self._model(returns, start)
                if params is None:
                    continue
                begin = max(start, done)
                rows = np.arange(begin, end)[:, None] + np.arange(1 - WINDOW, 1)
                inputs = returns[rows][:, :, coins].transpose(1, 2, 0)
                complete = np.isfinite(inputs).all(axis=0)
                output = predict(params, np.nan_to_num(inputs))
                new[begin - done:end - done, coins] = np.where(complete, output, np.nan).T
            self._forecasts = np.vstack([self._forecasts, new])
            self._returns = returns.copy()
        return self._forecasts[:days]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        dates = prices.index
        coins = [t for t in self.universe
                 if t != BENCH and t in prices.columns and prices[t].notna().any()]
        if not coins or BENCH not in prices.columns:
            return {}

        close = prices[coins].to_numpy(dtype=float)
        bench = prices[BENCH].to_numpy(dtype=float)
        returns = np.full(close.shape, np.nan)
        with np.errstate(divide="ignore", invalid="ignore"):
            ratio = close / bench[:, None]
            returns[1:] = ratio[1:] / ratio[:-1] - 1.0
        returns[~np.isfinite(returns)] = np.nan

        forecasts = self._forecast_history(returns.astype(np.float32), dates)

        day = dates.to_numpy().astype("datetime64[D]").astype(np.int64)
        first_day = day[np.argmax(np.isfinite(close), axis=0)]
        cutoff = np.datetime64(OLD_ENOUGH_DATE, "D").astype(np.int64)
        old_enough = (first_day <= cutoff) | ((day[:, None] - first_day) > MIN_AGE_DAYS)
        volume = ctx.bars["volume"][coins].to_numpy(dtype=float)
        eligible = (volume > MIN_VOLUME) & old_enough & np.isfinite(forecasts)

        enough = np.flatnonzero(eligible.sum(axis=1) >= MIN_COINS)
        today = len(dates) - 1
        if enough.size == 0 or today - int(enough[0]) < MIN_RECORD:
            return {}
        start = int(enough[0])

        score = np.where(eligible & (forecasts > 0.0), forecasts, -np.inf)
        order = np.argsort(-score, axis=1, kind="stable")
        positives = np.isfinite(score).sum(axis=1)

        # Column n - 1 of ``record`` is the daily return of the top-n portfolio.
        ranked_next = np.take_along_axis(returns[start + 1:], order[start:today], axis=1)
        selected = np.arange(len(coins)) < positives[start:today, None]
        valid = selected & np.isfinite(ranked_next)
        total = np.cumsum(np.where(valid, ranked_next, 0.0), axis=1)
        count = np.cumsum(valid, axis=1)
        record = total / np.maximum(count, 1)

        varies = np.ptp(record, axis=0) > 0.0
        if not varies.any():
            return {}
        sharpe = np.full(len(coins), -np.inf)
        sharpe[varies] = record[:, varies].mean(axis=0) / record[:, varies].std(axis=0)
        best_n = int(np.argmax(sharpe)) + 1

        k = min(best_n, int(positives[today]))
        if k == 0:
            return {}
        target = {coins[j]: float(SCALE / k) for j in order[today, :k].tolist()}
        target[BENCH] = -SCALE
        return target

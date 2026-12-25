"""Neural-network stock selection from price signals.

Paper: Drobetz, W. and Otto, T. (2021), "Empirical asset pricing via machine
learning: evidence from the European stock market", Journal of Asset Management.
doi:10.1057/s41260-021-00237-x

Rules (meta.json "rules"):
1. Rebalance at the close of the last session of each month (date t). Month-end
   closes are the adjusted closes on the last session of each calendar month;
   months are counted as 0 (t), 1 (one month-end earlier), and so on. The model
   needs 24 month-end closes (months 0 to 23); if fewer are available, hold no
   positions.
2. Universe: S&P 500 members on date t. For any stock and formation month s, the
   observation is used only if all its month-end closes from s-12 months to s
   exist and it has daily closes over the 252 sessions ending at s (at most 5%
   missing, forward-filled).
3. For each stock at a formation month-end s, compute seven characteristics from
   prices up to s: (1) return over the last 1 month; (2) return from 6 months
   before s to 1 month before s; (3) return from 12 months before s to 1 month
   before s; (4) standard deviation of daily returns over the last 63 sessions;
   (5) largest daily return over the last 21 sessions; (6) close at s divided by
   the highest daily close of the last 252 sessions; (7) beta of daily returns
   over the last 252 sessions against the equal-weighted average daily return of
   the eligible stocks.
4. Within each formation month, rank every characteristic across the eligible
   stocks and rescale the ranks linearly to the range -1 to +1.
5. The training target for formation month s is the stock's return from
   month-end s to the next month-end, ranked across the stocks of that month and
   rescaled to -1 to +1.
6. Training data: pool the 11 most recent formation months whose next-month
   return is already known (s from 11 months before t to 1 month before t).
   Retrain from scratch at every rebalance; no data after t is used.
7. Model: feed-forward network with the 7 inputs, one hidden layer of 16 ReLU
   units and one linear output. Loss is mean squared error plus an L2 penalty of
   0.001 times the sum of squared weights (biases not penalised). Train with
   full-batch Adam (learning rate 0.01, beta1 0.9, beta2 0.999, epsilon 1e-8)
   for 200 epochs.
8. Train 5 such networks with fixed random seeds 0 to 4 (weights drawn from a
   normal distribution with standard deviation sqrt(2 / number of inputs to the
   layer), biases zero) and average their forecasts.
9. Forecast: compute the ranked characteristics of the eligible stocks at date t
   and apply the averaged model.
10. Sort the eligible stocks by forecast. With N eligible stocks and
    k = floor(N/10), buy the k highest and short the k lowest.
11. Weights: equal within each side, totalling +50% of NAV long and -50% short
    (gross exposure 100%). All other stocks have zero weight. Positions are held
    until the next month-end.

Implementation notes
* Random draws: numpy's random module is not allowed, so each seed drives a
  SplitMix64 generator whose uniforms are turned into normals by Box-Muller.
  One stream per seed fills the hidden weights first, then the output weights.
* Month-end closes are the raw closes on the last row of each calendar month in
  the window (never forward-filled). The decision date is month 0. This also
  applies to the engine's forced first decision, which is not a month-end.
* "At most 5% missing" means at least 240 raw closes in the 252-session window.
  Daily returns, used for characteristics 4, 5 and 7, come from closes
  forward-filled for at most 5 sessions.
* Standard deviation is the sample standard deviation. Beta uses the days on
  which both the stock's and the average return exist.
* Ranks use average ties, mapped as 2 * (rank - 1) / (n - 1) - 1. A stock with
  no next month-end close is left out of that month's training data.
* Forecast ties are ordered by ticker name.
* From the extraction notes: hold nothing if fewer than 100 stocks are eligible
  at t or there are fewer than 500 training observations.
* lookback = 500 sessions covers month 23 and the 252 sessions before the
  oldest formation month.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MONTHS_NEEDED = 24
TRAIN_MONTHS = 11
HISTORY_MONTHS = 12
DAILY_WINDOW = 252
MIN_DAILY_CLOSES = 240  # at most 5% of 252 missing
FILL_LIMIT = 5
VOL_WINDOW = 63
MAX_WINDOW = 21

HIDDEN = 16
L2 = 0.001
LEARNING_RATE = 0.01
BETA1 = 0.9
BETA2 = 0.999
EPSILON = 1e-8
EPOCHS = 200
SEEDS = (0, 1, 2, 3, 4)

MIN_ELIGIBLE = 100
MIN_TRAIN_OBS = 500
SIDE_WEIGHT = 0.5

MASK64 = (1 << 64) - 1


def _normals(seed: int, count: int) -> np.ndarray:
    """Deterministic standard normal draws: SplitMix64 plus Box-Muller."""
    state = seed
    uniforms = []
    for _ in range(count + count % 2):
        state = (state + 0x9E3779B97F4A7C15) & MASK64
        z = state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
        z = z ^ (z >> 31)
        uniforms.append(((z >> 11) + 0.5) / float(1 << 53))
    u = np.array(uniforms)
    radius = np.sqrt(-2.0 * np.log(u[0::2]))
    angle = 2.0 * math.pi * u[1::2]
    return np.concatenate([radius * np.cos(angle), radius * np.sin(angle)])[:count]


def _rank_scale(data: pd.DataFrame | pd.Series) -> pd.DataFrame | pd.Series:
    """Cross-sectional ranks rescaled linearly to [-1, +1]."""
    return 2.0 * (data.rank(method="average") - 1.0) / (len(data) - 1) - 1.0


def _characteristics(
    raw: pd.DataFrame,
    returns: pd.DataFrame,
    month_close: np.ndarray,
    pos: int,
    s: int,
) -> pd.DataFrame:
    """Seven characteristics of the eligible stocks at formation month s.

    ``month_close[k]`` holds the closes k month-ends before t, and ``pos`` is the
    row of month-end s in ``raw``.
    """
    start = max(pos - DAILY_WINDOW + 1, 0)
    window = raw.iloc[start:pos + 1]
    has_months = np.isfinite(month_close[s:s + HISTORY_MONTHS + 1]).all(axis=0)
    has_days = window.notna().sum().to_numpy() >= MIN_DAILY_CLOSES
    eligible = np.flatnonzero(has_months & has_days)
    tickers = raw.columns[eligible]
    if len(tickers) < 2:
        return pd.DataFrame()

    daily = returns.iloc[start:pos + 1, eligible]
    market = daily.mean(axis=1).to_numpy()[:, None]
    values = daily.to_numpy()
    valid = np.isfinite(values) & np.isfinite(market)
    count = valid.sum(axis=0)
    x = np.where(valid, values, 0.0)
    y = np.where(valid, market, 0.0)
    x_dev = np.where(valid, x - x.sum(axis=0) / count, 0.0)
    y_dev = np.where(valid, y - y.sum(axis=0) / count, 0.0)
    beta = (x_dev * y_dev).sum(axis=0) / (y_dev ** 2).sum(axis=0)

    now = month_close[s, eligible]
    one = month_close[s + 1, eligible]
    six = month_close[s + 6, eligible]
    twelve = month_close[s + 12, eligible]
    chars = pd.DataFrame(
        {
            "ret_1": now / one - 1.0,
            "ret_6_1": one / six - 1.0,
            "ret_12_1": one / twelve - 1.0,
            "vol": daily.iloc[-VOL_WINDOW:].std().to_numpy(),
            "max_ret": daily.iloc[-MAX_WINDOW:].max().to_numpy(),
            "to_high": now / window.iloc[:, eligible].max().to_numpy(),
            "beta": beta,
        },
        index=tickers,
    )
    return chars.replace([np.inf, -np.inf], np.nan).dropna()


def _train_and_forecast(x: np.ndarray, y: np.ndarray, x_new: np.ndarray, seed: int) -> np.ndarray:
    """Train one network with full-batch Adam and forecast ``x_new``."""
    n_obs, n_in = x.shape
    draws = _normals(seed, n_in * HIDDEN + HIDDEN)
    params = [
        draws[:n_in * HIDDEN].reshape(n_in, HIDDEN) * math.sqrt(2.0 / n_in),
        np.zeros(HIDDEN),
        draws[n_in * HIDDEN:] * math.sqrt(2.0 / HIDDEN),
        np.zeros(1),
    ]
    first = [np.zeros_like(p) for p in params]
    second = [np.zeros_like(p) for p in params]

    for step in range(1, EPOCHS + 1):
        w1, b1, w2, b2 = params
        pre = x @ w1 + b1
        hidden = np.maximum(pre, 0.0)
        out = hidden @ w2 + b2[0]
        d_out = 2.0 * (out - y) / n_obs
        d_pre = np.outer(d_out, w2) * (pre > 0.0)
        grads = [
            x.T @ d_pre + 2.0 * L2 * w1,
            d_pre.sum(axis=0),
            hidden.T @ d_out + 2.0 * L2 * w2,
            np.array([d_out.sum()]),
        ]
        first = [BETA1 * m + (1.0 - BETA1) * g for m, g in zip(first, grads)]
        second = [BETA2 * v + (1.0 - BETA2) * g ** 2 for v, g in zip(second, grads)]
        params = [
            p - LEARNING_RATE * (m / (1.0 - BETA1 ** step))
            / (np.sqrt(v / (1.0 - BETA2 ** step)) + EPSILON)
            for p, m, v in zip(params, first, second)
        ]

    w1, b1, w2, b2 = params
    return np.maximum(x_new @ w1 + b1, 0.0) @ w2 + b2[0]


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        raw = prices[sorted(prices.columns)]
        periods = raw.index.to_period("M")
        is_month_last = np.append(periods[1:] != periods[:-1], True)
        # ends[k] is the row of the month-end k months before t.
        ends = np.flatnonzero(is_month_last)[::-1]
        if len(ends) < MONTHS_NEEDED:
            return {}
        ends = ends[:MONTHS_NEEDED]
        month_close = raw.iloc[ends].to_numpy(dtype=float)
        filled = raw.ffill(limit=FILL_LIMIT)
        returns = filled / filled.shift(1) - 1.0

        current = _characteristics(raw, returns, month_close, int(ends[0]), 0)
        if len(current) < MIN_ELIGIBLE:
            return {}

        features = []
        targets = []
        for s in range(TRAIN_MONTHS, 0, -1):
            chars = _characteristics(raw, returns, month_close, int(ends[s]), s)
            if len(chars) < 2:
                continue
            ranked = _rank_scale(chars)
            columns = raw.columns.get_indexer(chars.index)
            next_return = pd.Series(
                month_close[s - 1, columns] / month_close[s, columns] - 1.0,
                index=chars.index,
            ).dropna()
            if len(next_return) < 2:
                continue
            features.append(ranked.loc[next_return.index].to_numpy())
            targets.append(_rank_scale(next_return).to_numpy())

        if sum(len(t) for t in targets) < MIN_TRAIN_OBS:
            return {}
        x = np.vstack(features)
        y = np.concatenate(targets)
        x_new = _rank_scale(current).to_numpy()
        forecast = np.mean(
            [_train_and_forecast(x, y, x_new, seed) for seed in SEEDS], axis=0
        )

        # current.index is in ticker order, so a stable sort breaks ties by name.
        order = np.argsort(-forecast, kind="stable")
        k = len(order) // 10
        if k == 0:
            return {}
        target = {str(current.index[i]): SIDE_WEIGHT / k for i in order[:k]}
        target.update({str(current.index[i]): -SIDE_WEIGHT / k for i in order[-k:]})
        return target

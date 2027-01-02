"""Random-forest volatility weights with a VaR cap on US equity ETFs.

Paper: Inakollu, M. V., Sibanbayeva, S. Y., Bildebayeva, A. B., Arzikulova, R. K.,
Akylbekova, A. A. and Desh, J. (2026), "Assessing the Impact of Machine Learning on
Investment Risk Evaluation in AI-Powered Financial Decision-Making", Computer and
Decision Making: An International Journal 4(1s), 1077-1095.
doi:10.1922/comdem.v4i1s.19846

Rules (meta.json "rules"):
1. Trade only SPY, QQQ and IWM, long or flat, with no leverage. Any weight not in
   the ETFs stays in cash. ^VIX is a model input only and always has weight 0.
2. Observation dates are the first NYSE session of each calendar week and the first
   session of that week falling on a Thursday or Friday (our choice), about 104 a
   year. All returns, windows, forecasts and weight changes use only the adjusted
   closes on these dates, counted from the first one in 2015.
3. For each ETF, r_t = ln(P_t / P_(t-1)) between consecutive observations. The six
   predictors at observation t are: r_t; the absolute value of r_t; the sample
   standard deviations of the last 5, 21 and 60 returns, each including r_t; and
   the VIX close at t.
4. The training target for the predictors at observation s is the squared log
   return of the same ETF from s to s+1.
5. At the first observation date of each calendar quarter, fit a separate model for
   each ETF on all rows so far whose target is already known, starting with the
   61st observation (expanding window). Keep the model fixed for the rest of the
   quarter. Hold only cash until a quarterly fit has at least 540 such rows, the
   size of the paper's first training set; this is expected around late 2020 or the
   start of 2021.
6. Each model is a random forest regression: 200 trees, each grown on a bootstrap
   sample of the training rows; maximum depth 8; at least 5 samples in every leaf;
   splits chosen by the largest reduction in squared error over all six predictors;
   forecast equal to the average of the trees; random seed 42.
7. At each observation date t, the volatility forecast of each ETF for the next
   interval is the square root of max(forest forecast of the squared return, 0).
8. Initial weights are proportional to 1 / max(volatility forecast, 0.00001) and
   sum to 1 across the three ETFs.
9. Cap each ETF at 50%. Give any excess to the ETFs below the cap in proportion to
   their initial weights (our choice), repeating until no weight exceeds 50%. No
   weight is negative.
10. Build the forecast covariance matrix D C D, where D is the diagonal matrix of
    the three volatility forecasts and C is the correlation matrix of the ETFs'
    returns over the last 60 observations up to t.
11. Portfolio VaR = 1.644854 * sqrt(w' D C D w). If it exceeds 0.015, multiply all
    three ETF weights by 0.015 / VaR and leave the remainder in cash; otherwise
    keep the weights unchanged.
12. Set the new target weights at each observation date. On all other sessions
    return no change, so positions drift until the next observation date.

Implementation notes
* A week is Monday to Sunday (the ISO week). A missing VIX close is forward-filled.
* Observation index 0 is the first observation in 2015. A refit at observation q
  (the first one of the quarter) trains on rows s = 60..q-1, whose targets end at
  q or earlier.
* No state is kept between calls. The quarter's forest is rebuilt at each
  observation date from the same rows and the same seed, so it is the same model
  all quarter. Only the branch of each tree that today's predictors follow is
  grown: a node's split depends only on its own rows, so the forecast equals that
  of the fully grown tree.
* Bootstrap draws come from a SplitMix64 hash of (seed 42, quarter, ETF, draw
  number). Repeated rows count toward the leaf minimum. Split thresholds are
  midpoints between distinct values in the node; ties go to the first predictor and
  the lowest threshold. A node with a constant target is not split.
* Targets are multiplied by 1e4 inside the forest and the forecast is scaled back.
* lookback = 1450 sessions from 2015 is about when the first quarterly fit has 540
  rows (late 2020), so the backtest starts there. The engine trades at the next
  session's close.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = ["SPY", "QQQ", "IWM"]
VIX = "^VIX"
FIRST_DATE = pd.Timestamp("2015-01-01")
STD_WINDOWS = (5, 21, 60)
FIRST_ROW = 60
MIN_ROWS = 540
N_TREES = 200
MAX_DEPTH = 8
MIN_LEAF = 5
SEED = 42
TARGET_SCALE = 1e4
MIN_VOL = 0.00001
CAP = 0.50
CORR_WINDOW = 60
Z_95 = 1.644854
VAR_LIMIT = 0.015


def _observation_mask(index: pd.DatetimeIndex) -> np.ndarray:
    """First session of each week, and the first Thursday or Friday session of it."""
    weeks = index.to_period("W")
    mask = ~weeks.duplicated()
    late = np.flatnonzero(index.day_of_week >= 3)
    mask[late[~weeks[late].duplicated()]] = True
    return mask


def _bootstrap_counts(n: int, stream: int) -> np.ndarray:
    """How often each of n rows is drawn in each tree (trees x rows)."""
    z = np.arange(N_TREES * n, dtype=np.uint64) + np.uint64((SEED << 56) + (stream << 32))
    z = z + np.uint64(0x9E3779B97F4A7C15)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    z = z ^ (z >> np.uint64(31))
    draws = (z % np.uint64(n)).astype(np.int64).reshape(N_TREES, n)
    draws = draws + np.arange(N_TREES)[:, None] * n
    return np.bincount(draws.ravel(), minlength=N_TREES * n).reshape(N_TREES, n).astype(float)


def _forest_forecast(x: np.ndarray, y: np.ndarray, query: np.ndarray, stream: int) -> float:
    """Random-forest regression forecast at ``query``, all trees grown level by level."""
    counts = _bootstrap_counts(len(y), stream)  # rows of each tree's current node
    columns = x.T
    order = np.argsort(columns, axis=1, kind="stable")
    ordered = np.take_along_axis(columns, order, axis=1)
    live = np.arange(N_TREES)
    for _ in range(MAX_DEPTH):
        node = counts[live]
        present = node > 0.0
        varying = np.where(present, y, -np.inf).max(axis=1) > np.where(present, y, np.inf).min(axis=1)
        total_n = node.sum(axis=1)
        total_y = node @ y
        rows = np.arange(len(live))
        best_score = np.full(len(live), -np.inf)
        best_feature = np.zeros(len(live), dtype=int)
        best_value = np.zeros(len(live))
        for f in range(len(columns)):
            sorted_counts = node[:, order[f]]
            left_n = np.cumsum(sorted_counts, axis=1)[:, :-1]
            left_y = np.cumsum(sorted_counts * y[order[f]], axis=1)[:, :-1]
            right_n = total_n[:, None] - left_n
            right_y = total_y[:, None] - left_y
            allowed = (ordered[f, 1:] > ordered[f, :-1]) & (left_n >= MIN_LEAF) & (right_n >= MIN_LEAF)
            # Maximising this is the same as the largest reduction in squared error.
            gain = left_y ** 2 / np.maximum(left_n, 1.0) + right_y ** 2 / np.maximum(right_n, 1.0)
            score = np.where(allowed, gain, -np.inf)
            position = score.argmax(axis=1)
            top = score[rows, position]
            better = top > best_score
            best_score[better] = top[better]
            best_feature[better] = f
            best_value[better] = ordered[f, position[better]]
        split = varying & np.isfinite(best_score)
        if not split.any():
            break
        live = live[split]
        feature = best_feature[split]
        values = columns[feature]
        present = present[split]
        goes_left = values <= best_value[split][:, None]
        below = np.where(present & goes_left, values, -np.inf).max(axis=1)
        above = np.where(present & ~goes_left, values, np.inf).min(axis=1)
        query_left = query[feature] <= 0.5 * (below + above)
        counts[live] = counts[live] * (goes_left == query_left[:, None])
    leaves = (counts @ y) / counts.sum(axis=1)
    return float(leaves.mean())


def _features(returns: np.ndarray, vix: np.ndarray) -> np.ndarray:
    """The six predictors at every observation (observations x 6)."""
    series = pd.Series(returns)
    stds = [series.rolling(window).std().to_numpy() for window in STD_WINDOWS]
    return np.column_stack([returns, np.abs(returns), *stds, vix])


def _capped(initial: np.ndarray) -> np.ndarray:
    """Cap each weight, sharing the excess in proportion to the initial weights."""
    weight = initial.copy()
    while (weight > CAP + 1e-12).any():
        excess = float(np.maximum(weight - CAP, 0.0).sum())
        weight = np.minimum(weight, CAP)
        below = weight < CAP
        weight[below] += excess * initial[below] / initial[below].sum()
    return np.minimum(weight, CAP)


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "IWM", "^VIX"]
    rebalance = "D"
    lookback = 1450
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        history = prices.loc[prices.index >= FIRST_DATE].ffill()
        mask = _observation_mask(history.index)
        if not mask[-1]:
            return None

        cash = {ticker: 0.0 for ticker in self.universe}
        observed = history.loc[mask]
        quarters = observed.index.to_period("Q")
        refit = int(np.argmax(quarters == quarters[-1]))  # first observation of this quarter
        if refit - FIRST_ROW < MIN_ROWS:
            return cash

        log_price = np.log(observed[ETFS].to_numpy(dtype=float))
        returns = np.vstack([np.full(len(ETFS), np.nan), np.diff(log_price, axis=0)])
        vix = observed[VIX].to_numpy(dtype=float)
        refit_date = observed.index[refit]
        quarter_number = refit_date.year * 4 + refit_date.quarter - 1

        vol = np.zeros(len(ETFS))
        for i in range(len(ETFS)):
            features = _features(returns[:, i], vix)
            train_x = features[FIRST_ROW:refit]
            train_y = returns[FIRST_ROW + 1:refit + 1, i] ** 2 * TARGET_SCALE
            forecast = _forest_forecast(train_x, train_y, features[-1], quarter_number * 8 + i)
            vol[i] = math.sqrt(max(forecast / TARGET_SCALE, 0.0))

        inverse = 1.0 / np.maximum(vol, MIN_VOL)
        weight = _capped(inverse / inverse.sum())

        corr = np.nan_to_num(np.corrcoef(returns[-CORR_WINDOW:], rowvar=False))
        np.fill_diagonal(corr, 1.0)
        exposure = weight * vol
        value_at_risk = Z_95 * math.sqrt(max(float(exposure @ corr @ exposure), 0.0))
        if value_at_risk > VAR_LIMIT:
            weight = weight * (VAR_LIMIT / value_at_risk)

        target = dict(cash)
        for ticker, value in zip(ETFS, weight):
            target[ticker] = float(value)
        return target

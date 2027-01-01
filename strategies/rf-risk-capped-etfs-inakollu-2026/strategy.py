"""Random forest volatility weights with a VaR cap on US equity ETFs.

Paper: Inakollu, M. V., Sibanbaeva, S. E., Bildebayeva, A. B., Arzikulova, R. K.,
Ashimova, A. A. and Desh, J. (2026), "Assessing the Impact of Machine Learning on
Investment Risk Evaluation in AI-Powered Financial Decision-Making", Computer and
Decision Making: An International Journal 4(1s), 1077-1095.
doi:10.1922/comdem.v4i1s.19846

Rules (meta.json "rules"):
1. Observation days are the Tuesday and Friday NYSE sessions, about 100 a year
   (our choice). A holiday on one of these days means that observation is skipped.
   All returns, windows and forecasts are counted in observations. The strategy
   trades only on observation days; on other days it returns no change. ^VIX is a
   signal only and always has weight 0.
2. For each of SPY, QQQ and IWM, compute the log return between consecutive
   observation closes. The six predictors at observation t are: the latest return,
   its absolute value, the sample standard deviations of the last 5, 21 and 60
   observation returns (including the latest), and the VIX close on day t.
3. The training target for a row at observation t is the squared log return from
   t to the next observation. Only rows with all predictors available and a
   target already known on the fitting date are used.
4. Refit on the first observation day of each calendar quarter, separately for
   each ETF, using all preceding complete rows within the history available then
   (at most about 700 sessions). Keep that forest for the rest of the quarter and
   feed it the current predictors at every observation.
5. The model is a random forest regression of 200 trees with maximum depth 8, at
   least 5 samples in each leaf, a bootstrap sample for each tree, all six
   predictors considered at every split, squared-error splitting and random seed
   42. The forecast is the average of the tree outputs.
6. The volatility forecast for each ETF is the square root of the predicted
   squared return, with negative predictions set to zero.
7. Initial weights are proportional to 1 / max(forecast volatility, 0.00001) and
   sum to 1 across the three ETFs.
8. No ETF may exceed 50%. Excess above the cap is redistributed to the uncapped
   ETFs in proportion to their weights (our choice of method), repeating until
   all are at or below 50%. No short positions and no leverage.
9. Build the covariance matrix from the three volatility forecasts and the
   correlation matrix of the last 60 observation log returns. Forecast portfolio
   VaR is 1.644854 times the square root of w' S w. Multiply all ETF weights by
   min(1, 0.015 / VaR) and leave the remainder in cash.

Implementation notes
* The strategy keeps no state. On each observation day the quarter's forests are
  rebuilt from exactly the same data: the 685 sessions ending on the refit date.
  lookback = 750 keeps that whole window visible until the quarter ends.
* The forest is written in numpy. The validator does not allow numpy's random
  generators, so bootstrap rows come from a SplitMix64 sequence seeded with 42
  (restarted for every ETF and fit).
* Only the prediction for the current predictors is needed, so each tree grows
  just the branch that contains them. The result equals that of the full tree,
  because all features are searched at every split.
* Split thresholds are midpoints between adjacent distinct values in the node.
  Ties go to the first predictor, then the lowest threshold. A node with a
  constant target is not split.
* Targets are multiplied by 1e4 while fitting and the predictions scaled back.
* A missing ^VIX close is forward-filled. With fewer than 100 training rows the
  strategy holds cash.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = ["SPY", "QQQ", "IWM"]
VIX = "^VIX"
OBS_WEEKDAYS = [1, 4]  # Tuesday, Friday
STD_WINDOWS = [5, 21, 60]
CORR_WINDOW = 60
TRAIN_SESSIONS = 685
MIN_TRAIN_ROWS = 100

N_TREES = 200
MAX_DEPTH = 8
MIN_LEAF = 5
SEED = 42
TARGET_SCALE = 1e4
TIE_TOL = 1e-12

VOL_FLOOR = 0.00001
CAP = 0.50
Z_95 = 1.644854
VAR_LIMIT = 0.015


def _observations(daily: pd.DataFrame) -> pd.DataFrame:
    return daily[daily.index.day_of_week.isin(OBS_WEEKDAYS)]


def _predictors(obs: pd.DataFrame, ticker: str) -> tuple[pd.DataFrame, pd.Series]:
    """The six predictors and the next-observation squared return."""
    returns = np.log(obs[ticker]).diff()
    columns = {"ret": returns, "abs_ret": returns.abs()}
    for window in STD_WINDOWS:
        columns[f"std_{window}"] = returns.rolling(window).std()
    columns["vix"] = obs[VIX]
    return pd.DataFrame(columns), returns.shift(-1) ** 2


def _bootstrap_rows(n: int) -> np.ndarray:
    """(N_TREES, n) row numbers drawn with replacement (SplitMix64, seed 42)."""
    counter = np.arange(1, N_TREES * n + 1, dtype=np.uint64)
    z = counter * np.uint64(0x9E3779B97F4A7C15) + np.uint64(SEED)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    z = z ^ (z >> np.uint64(31))
    return (z % np.uint64(n)).astype(np.int64).reshape(N_TREES, n)


def _forest_predict(x_train: np.ndarray, y: np.ndarray, x_now: np.ndarray) -> float:
    """Random forest regression prediction at x_now, all trees grown together."""
    n = len(y)
    tree = np.arange(N_TREES)
    flat = (_bootstrap_rows(n) + n * tree[:, None]).ravel()
    # counts[k, i]: copies of row i in the node of tree k that contains x_now.
    counts = np.bincount(flat, minlength=N_TREES * n).reshape(N_TREES, n).astype(float)
    orders = np.argsort(x_train, axis=0, kind="stable")

    for _ in range(MAX_DEPTH):
        best_score = np.full(N_TREES, -np.inf)
        best_feature = np.zeros(N_TREES, dtype=np.int64)
        best_threshold = np.zeros(N_TREES)
        for f in range(x_train.shape[1]):
            order = orders[:, f]
            x = x_train[order, f]
            w = counts[:, order]
            left_n = np.cumsum(w, axis=1)
            left_s = np.cumsum(w * y[order], axis=1)
            right_n = left_n[:, -1:] - left_n
            right_s = left_s[:, -1:] - left_s
            # Next larger-or-equal value present in the node after each position.
            present_x = np.where(w > 0, x, np.inf)
            from_here = np.minimum.accumulate(present_x[:, ::-1], axis=1)[:, ::-1]
            next_x = np.column_stack([from_here[:, 1:], np.full(N_TREES, np.inf)])
            valid = (w > 0) & (next_x > x) & (left_n >= MIN_LEAF) & (right_n >= MIN_LEAF)
            # Maximising this is the same as the largest drop in squared error.
            gain = left_s**2 / np.maximum(left_n, 1.0) + right_s**2 / np.maximum(right_n, 1.0)
            score = np.where(valid, gain, -np.inf)
            pos = np.argmax(score, axis=1)
            top = score[tree, pos]
            better = top > best_score * (1.0 + TIE_TOL)
            best_score = np.where(better, top, best_score)
            best_feature = np.where(better, f, best_feature)
            best_threshold = np.where(better, 0.5 * (x[pos] + next_x[tree, pos]), best_threshold)

        present = counts > 0
        varies = np.where(present, y, -np.inf).max(axis=1) > np.where(present, y, np.inf).min(axis=1)
        split = np.isfinite(best_score) & varies
        if not split.any():
            break
        row_left = x_train.T[best_feature] <= best_threshold[:, None]
        now_left = x_now[best_feature] <= best_threshold
        drop = split[:, None] & (row_left != now_left[:, None])
        counts = np.where(drop, 0.0, counts)

    leaf_means = (counts * y).sum(axis=1) / counts.sum(axis=1)
    return float(leaf_means.mean())


def _apply_cap(w: np.ndarray) -> np.ndarray:
    """Move weight above CAP to the uncapped ETFs, pro rata, until none exceeds it."""
    capped = w.copy()
    while (capped > CAP + 1e-12).any():
        over = capped > CAP
        excess = float((capped[over] - CAP).sum())
        capped[over] = CAP
        free = capped < CAP
        capped[free] += excess * capped[free] / capped[free].sum()
    return np.minimum(capped, CAP)


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "IWM", "^VIX"]
    rebalance = "D"
    lookback = 750

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.date.day_of_week not in OBS_WEEKDAYS:
            return None

        cash = {ticker: 0.0 for ticker in self.universe}
        daily = prices.ffill()
        obs = _observations(daily)

        # Refit date: first observation day of the current calendar quarter.
        quarters = obs.index.to_period("Q")
        refit_date = obs.index[quarters == quarters[-1]][0]
        train_obs = _observations(daily.loc[:refit_date].iloc[-TRAIN_SESSIONS:])

        forecasts = []
        for ticker in ETFS:
            train_x, target = _predictors(train_obs, ticker)
            complete = train_x.notna().all(axis=1) & target.notna()
            now_x = _predictors(obs, ticker)[0].iloc[-1].to_numpy(dtype=float)
            if int(complete.sum()) < MIN_TRAIN_ROWS or not np.isfinite(now_x).all():
                return cash
            predicted = _forest_predict(
                train_x[complete].to_numpy(dtype=float),
                target[complete].to_numpy(dtype=float) * TARGET_SCALE,
                now_x,
            ) / TARGET_SCALE
            forecasts.append(np.sqrt(max(predicted, 0.0)))
        vol = np.array(forecasts)

        inverse = 1.0 / np.maximum(vol, VOL_FLOOR)
        w = _apply_cap(inverse / inverse.sum())

        returns = np.log(obs[ETFS]).diff().iloc[-CORR_WINDOW:]
        corr = returns.corr().to_numpy(dtype=float)
        cov = np.outer(vol, vol) * corr
        value_at_risk = Z_95 * float(np.sqrt(max(float(w @ cov @ w), 0.0)))
        if value_at_risk > 0.0:
            w = w * min(1.0, VAR_LIMIT / value_at_risk)

        result = dict(cash)
        for ticker, weight in zip(ETFS, w):
            result[ticker] = float(weight)
        return result

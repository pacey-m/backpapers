"""Random-forest volatility weights with a VaR cap on SPY, QQQ and IWM.

Paper: Inakollu, M. V., Sibanbaeva, S. E., Bildebayeva, A. B., Arzikulova, R. K.,
Ashimova, A. A. and Desh, J. (2026), "Assessing the Impact of Machine Learning on
Investment Risk Evaluation in AI-Powered Financial Decision-Making", Computer and
Decision Making: An International Journal 4(1s), 1077-1095.
doi:10.1922/comdem.v4i1s.19846

Rules (meta.json "rules"):
1. Trade SPY, QQQ and IWM and read ^VIX, which is never held. The strategy works on
   about 100 observation dates a year. Within each calendar year, number the NYSE
   sessions k = 0, 1, 2, ...; session k is an observation date if k = 0 or
   floor(100k/252) > floor(100(k-1)/252). Decide only on observation dates and
   return "no change" on all other sessions.
2. Build each ETF's series from observation-date closes only, starting in 2015. The
   interval log return is r_t = ln(P_t / P_t-1) between consecutive observations.
   The six predictors at observation t are r_t, |r_t|, the sample standard
   deviations of the last 5, 21 and 60 interval returns (each including r_t), and
   the VIX close on date t.
3. The target of row t is r_t+1 squared. Number the observations from 0 and use only
   rows from number 60 onward. Hold no position until a training set has at least
   540 complete rows with known targets.
4. Re-estimate at the first observation date of each calendar quarter, on an
   expanding window: all complete rows whose target interval ends on or before that
   date. Keep that model for the whole quarter, feeding it the current predictors at
   each observation.
5. A separate random forest for each ETF: 200 regression trees, each on a bootstrap
   sample of the training rows of the same size, maximum depth 8, at least 5 rows in
   every leaf, all six predictors considered at every split, splits chosen by
   squared error, and random seed 42. The forecast is the average of the trees.
6. Forecast volatility is sqrt(max(forecast, 0)). Initial weights are proportional
   to 1 / max(volatility, 0.00001) and sum to 1.
7. Cap each ETF at 50%. Give the excess to the uncapped ETFs in proportion to their
   weights, repeating until no weight is above 50%. No short selling or leverage.
8. Compute the correlation matrix C of the three ETFs' last 60 interval returns,
   including the current one, and form D C D (D = forecast volatilities). Predicted
   portfolio VaR is 1.644854 * sqrt(w' D C D w). Multiply all weights by
   min(1, 0.015 / VaR). The remainder stays in cash.

Implementation notes
* The session number k is counted from the price index, which holds every session
  since 2015 (expanding = True). lookback = 1512 is the first session of 2021, the
  first date expected to have 540 training rows.
* No state is kept, so each observation date refits the quarter's forest from the
  same training rows (they depend only on the quarter's first observation date).
* Only the branch of each tree that the current predictors fall into is grown. With
  all predictors considered at every split, a node's split depends only on its own
  rows, so the forecast equals that of the fully grown tree.
* The bootstrap draws come from a SplitMix64 sequence seeded with 42. As in
  scikit-learn, draw counts are sample weights and the 5-row leaf minimum counts
  distinct rows.
* Thresholds are midpoints between adjacent distinct values. A node stops at depth
  8, when no split is valid or when its target is constant. Equal scores go to the
  first predictor and the lowest threshold.
* Targets are multiplied by 1e4 for fitting and divided back afterwards.
* A VaR of 0 leaves the weights unscaled.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

ETFS = ["SPY", "QQQ", "IWM"]
VIX = "^VIX"
HISTORY_START = pd.Timestamp("2015-01-01")
OBS_PER_YEAR = 100
SESSIONS_PER_YEAR = 252
STD_WINDOWS = (5, 21, 60)
FIRST_ROW = 60
MIN_TRAIN_ROWS = 540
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
    """True on observation dates, numbering sessions from 0 within each year."""
    years = np.asarray(index.year)
    rows = np.arange(len(years))
    new_year = np.r_[True, years[1:] != years[:-1]]
    k = rows - np.maximum.accumulate(np.where(new_year, rows, 0))
    step = (OBS_PER_YEAR * k) // SESSIONS_PER_YEAR > (OBS_PER_YEAR * (k - 1)) // SESSIONS_PER_YEAR
    return (k == 0) | step


def _bootstrap_counts(n_rows: int) -> np.ndarray:
    """How often each row is drawn in each tree, shape (trees, rows)."""
    z = np.arange(1, N_TREES * n_rows + 1, dtype=np.uint64) * np.uint64(0x9E3779B97F4A7C15) + np.uint64(SEED)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    z = z ^ (z >> np.uint64(31))
    draws = (z % np.uint64(n_rows)).astype(np.int64).reshape(N_TREES, n_rows)
    flat = draws + n_rows * np.arange(N_TREES)[:, None]
    return np.bincount(flat.ravel(), minlength=N_TREES * n_rows).reshape(N_TREES, n_rows)


def _forest_forecast(x: np.ndarray, y: np.ndarray, query: np.ndarray) -> float:
    """Average over the trees of the leaf that ``query`` reaches; all trees are grown together."""
    n_rows, n_features = x.shape
    counts = _bootstrap_counts(n_rows)
    present = counts > 0
    # rows[f] lists each tree's distinct rows, tree after tree, sorted by predictor f.
    orders = np.argsort(x, axis=0, kind="stable").T
    rows = np.stack([order[np.nonzero(present[:, order])[1]] for order in orders])
    sizes = present.sum(axis=1)
    trees = np.arange(N_TREES)
    leaf = np.zeros(N_TREES)
    columns = np.arange(n_features)[:, None]

    for depth in range(MAX_DEPTH + 1):
        starts = np.cumsum(sizes) - sizes
        ends = starts + sizes - 1
        slot = np.repeat(np.arange(trees.size), sizes)
        entries = np.arange(slot.size)

        w = counts[trees[slot], rows]
        wy = w * y[rows]
        cum_w = np.cumsum(w, axis=1)
        cum_wy = np.cumsum(wy, axis=1)
        base_w = cum_w[:, starts] - w[:, starts]
        base_wy = cum_wy[:, starts] - wy[:, starts]
        node_w = cum_w[:, ends] - base_w
        node_wy = cum_wy[:, ends] - base_wy
        leaf[trees] = node_wy[0] / node_w[0]
        if depth == MAX_DEPTH:
            break

        left_w = cum_w - base_w[:, slot]
        left_wy = cum_wy - base_wy[:, slot]
        right_w = node_w[:, slot] - left_w
        right_wy = node_wy[:, slot] - left_wy
        n_left = entries - starts[slot] + 1
        n_right = sizes[slot] - n_left
        values = x[rows, columns]
        rises = np.zeros(values.shape, dtype=bool)
        rises[:, :-1] = values[:, 1:] > values[:, :-1]
        valid = rises & (n_left >= MIN_LEAF) & (n_right >= MIN_LEAF)
        # Minimising squared error is maximising this sum.
        score = np.where(valid, left_wy ** 2 / left_w + right_wy ** 2 / np.maximum(right_w, 1), -np.inf)

        per_feature = np.maximum.reduceat(score, starts, axis=1)
        feature = np.argmax(per_feature, axis=0)
        best = per_feature[feature, np.arange(trees.size)]
        target = y[rows[0]]
        varies = np.maximum.reduceat(target, starts) > np.minimum.reduceat(target, starts)
        split = (best > -np.inf) & varies
        if not split.any():
            break

        hits = np.flatnonzero(score[feature[slot], entries] == best[slot])
        cut = hits[np.searchsorted(hits, starts)]
        chosen = np.flatnonzero(split)
        f = feature[chosen]
        low = x[rows[f, cut[chosen]], f]
        high = x[rows[f, cut[chosen] + 1], f]
        middle = (low + high) / 2.0
        threshold = np.zeros(trees.size)
        threshold[chosen] = np.where(middle < high, middle, low)
        query_left = query[feature] <= threshold

        goes_left = x[rows, feature[slot]] <= threshold[slot]
        keep = split[slot] & (goes_left == query_left[slot])
        sizes = np.add.reduceat(keep[0].astype(np.int64), starts)[chosen]
        rows = rows[keep].reshape(n_features, -1)
        trees = trees[chosen]

    return float(leaf.mean())


def _cap_weights(w: np.ndarray) -> np.ndarray:
    """Cap each weight, handing the excess to the uncapped ones pro rata."""
    while (w > CAP + 1e-12).any():
        over = w > CAP
        excess = float((w[over] - CAP).sum())
        w = np.where(over, CAP, w)
        free = w < CAP
        w = np.where(free, w + excess * w / w[free].sum(), w)
    return w


class Strategy(BaseStrategy):
    universe = ["SPY", "QQQ", "IWM", "^VIX"]
    rebalance = "D"
    lookback = 1512
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        history = prices.loc[prices.index >= HISTORY_START]
        observed = _observation_mask(history.index)
        if not observed[-1]:
            return None
        obs = history.loc[observed]

        quarter = np.asarray(obs.index.year) * 4 + (np.asarray(obs.index.month) - 1) // 3
        first = int(np.argmax(quarter == quarter[-1]))  # the quarter's first observation
        if first - FIRST_ROW < MIN_TRAIN_ROWS:
            return {}

        close = obs[ETFS].to_numpy(dtype=float)
        vix = obs[VIX].to_numpy(dtype=float)
        returns = np.full(close.shape, np.nan)
        returns[1:] = np.log(close[1:] / close[:-1])

        vol = np.zeros(len(ETFS))
        for j in range(len(ETFS)):
            r = returns[:, j]
            stds = [pd.Series(r).rolling(n).std().to_numpy() for n in STD_WINDOWS]
            x = np.column_stack([r, np.abs(r), *stds, vix])
            # Row t's target ends at t + 1, which must not be after the quarter's first observation.
            x_train = x[FIRST_ROW:first]
            y_train = returns[FIRST_ROW + 1:first + 1, j] ** 2
            complete = np.isfinite(x_train).all(axis=1) & np.isfinite(y_train)
            if complete.sum() < MIN_TRAIN_ROWS:
                return {}
            if not np.isfinite(x[-1]).all():
                return None
            forecast = _forest_forecast(x_train[complete], y_train[complete] * TARGET_SCALE, x[-1]) / TARGET_SCALE
            vol[j] = np.sqrt(max(forecast, 0.0))

        inverse = 1.0 / np.maximum(vol, MIN_VOL)
        w = _cap_weights(inverse / inverse.sum())

        corr = np.corrcoef(returns[-CORR_WINDOW:], rowvar=False)
        exposure = w * vol
        value_at_risk = Z_95 * float(np.sqrt(max(float(exposure @ corr @ exposure), 0.0)))
        scale = min(1.0, VAR_LIMIT / value_at_risk) if value_at_risk > 0.0 else 1.0

        target = {ticker: float(w[j] * scale) for j, ticker in enumerate(ETFS)}
        target[VIX] = 0.0
        return target

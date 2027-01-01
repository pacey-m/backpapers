"""Random-forest risk-capped weights on Treasury, gold and crude oil futures.

Paper: Inakollu, M. V., Sibanbayeva, S. E., Bildebayeva, A. B., Arzikulova, R. K.,
Ashimova, A. A. and Desh, J. (2026), "Assessing the Impact of Machine Learning on
Investment Risk Evaluation in AI-Powered Financial Decision-Making", Computer and
Decision Making: An International Journal 4(1s), 1077-1095.
doi:10.1922/comdem.v4i1s.19846

Rules (meta.json "rules"):
1. The universe is three futures: 10-year Treasury note (ZN=F), gold (GC=F) and
   WTI crude oil (CL=F). Positions are long or flat only, with no leverage, and
   the unallocated share of the portfolio stays in cash.
2. Decide twice a week (our choice of days): on the first session of each
   calendar week, and on the first session of that week that falls on a Thursday
   or Friday. These are the observation dates. On all other sessions return no
   change.
3. For each market, compute the log return between consecutive observation
   dates. At each observation date the predictors are: this interval return, its
   absolute value, and the sample standard deviations of the last 5, 21 and 60
   interval returns, each including the current one. The VIX predictor is not
   used.
4. The target for each observation date is the squared log return over the
   following observation interval. Train one model per market, using only that
   market's own rows.
5. The model is a random forest regression of 200 trees with maximum depth 8, at
   least 5 observations in each leaf, bootstrap samples, squared-error splits
   over all five predictors and random seed 42. The forecast is the average of
   the trees' outputs.
6. Re-estimate the models once per calendar quarter, using only rows whose
   target was known by the last observation date of the previous quarter. Train
   on the most recent 200 such rows (our choice; fewer if fewer exist, but at
   least 150, otherwise stay in cash). Within the quarter, feed each new
   observation date's predictors into the fitted model.
7. Each market's forecast volatility is the square root of the predicted squared
   return, with negative predictions set to zero, and floored at 0.00001.
8. Starting weights are proportional to one over forecast volatility and sum
   to 1.
9. No market may exceed 50%. Set any weight above the cap to 50% and share the
   excess among the uncapped markets in proportion to their inverse
   volatilities, repeating until no weight is above the cap.
10. Build the covariance matrix from the three forecast volatilities and the
    correlation matrix of the last 60 interval returns. Predicted portfolio VaR
    is 1.644854 times the square root of w'(covariance)w.
11. If predicted VaR is above 0.015 per observation interval, multiply all three
    weights by 0.015 divided by VaR; otherwise leave them unchanged. The final
    weights are the targets until the next observation date.

Implementation notes
* A session is an observation date if it starts a new Monday-to-Sunday week, or
  if it is a Thursday or Friday and the previous session of the same week was
  earlier than Thursday. The first row of the window is never classed as one,
  because the session before it is not visible.
* No state is kept, so the forest is refitted on every observation date. Its
  training rows are fixed by the quarter's cutoff, so the model is the same
  throughout the quarter.
* The bootstrap draws come from a SplitMix64 generator seeded with 42, restarted
  for every fit.
* Only the branch of each tree that the current predictors fall into is grown.
  All five predictors are searched at every node, so the forecast equals that of
  the fully grown tree.
* Split ties go to the lowest predictor index, then the lowest threshold.
  Targets are multiplied by 1e4 while fitting.
* lookback = 750 sessions covers 200 training rows, their 60-return history and
  the observations since the cutoff.
* Correlations use observation dates on which all three markets have a price.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STD_WINDOWS = (5, 21, 60)
CORR_WINDOW = 60
TRAIN_ROWS = 200
MIN_TRAIN_ROWS = 150

N_TREES = 200
MAX_DEPTH = 8
MIN_LEAF = 5
SEED = 42
TARGET_SCALE = 1e4
TIE_TOLERANCE = 1e-12

VOL_FLOOR = 0.00001
CAP = 0.50
VAR_Z = 1.644854
VAR_LIMIT = 0.015

GOLDEN = np.uint64(0x9E3779B97F4A7C15)
MIX_1 = np.uint64(0xBF58476D1CE4E5B9)
MIX_2 = np.uint64(0x94D049BB133111EB)


def _bootstrap_counts(n_rows: int) -> np.ndarray:
    """(trees x rows) number of times each row is drawn into each tree."""
    size = N_TREES * n_rows
    z = np.arange(1, size + 1, dtype=np.uint64) * GOLDEN + np.uint64(SEED)
    z = (z ^ (z >> np.uint64(30))) * MIX_1
    z = (z ^ (z >> np.uint64(27))) * MIX_2
    z = z ^ (z >> np.uint64(31))
    draws = (z % np.uint64(n_rows)).astype(np.int64)
    offsets = np.repeat(np.arange(N_TREES), n_rows) * n_rows
    counts = np.bincount(offsets + draws, minlength=size)
    return counts.reshape(N_TREES, n_rows).astype(float)


def _forest_predict(x: np.ndarray, y: np.ndarray, x_new: np.ndarray) -> float:
    """Random-forest regression forecast at ``x_new``, all trees grown together."""
    n_rows, n_features = x.shape
    node = _bootstrap_counts(n_rows)  # copies of each row in each tree's node
    orders = [np.argsort(x[:, f], kind="stable") for f in range(n_features)]
    ranks = np.array([np.argsort(order) for order in orders])
    columns = x.T

    for _ in range(MAX_DEPTH):
        gains = np.full((N_TREES, n_features, n_rows - 1), -np.inf)
        for f, order in enumerate(orders):
            values = x[order, f]
            counts = node[:, order]
            cum_count = np.cumsum(counts, axis=1)
            cum_sum = np.cumsum(counts * y[order], axis=1)
            n_left = cum_count[:, :-1]
            n_right = cum_count[:, -1:] - n_left
            s_left = cum_sum[:, :-1]
            s_right = cum_sum[:, -1:] - s_left
            valid = (values[:-1] < values[1:]) & (n_left >= MIN_LEAF) & (n_right >= MIN_LEAF)
            # Maximising this is the same as minimising the children's squared error.
            gain = (s_left ** 2 / np.maximum(n_left, 1.0)
                    + s_right ** 2 / np.maximum(n_right, 1.0))
            gains[:, f, :] = np.where(valid, gain, -np.inf)

        flat = gains.reshape(N_TREES, -1)
        best = flat.max(axis=1)
        inside = node > 0
        varies = np.where(inside, y, -np.inf).max(axis=1) > np.where(inside, y, np.inf).min(axis=1)
        trees = np.flatnonzero(np.isfinite(best) & varies)
        if trees.size == 0:
            break

        cut = best[trees] - TIE_TOLERANCE * np.abs(best[trees])
        choice = np.argmax(flat[trees] >= cut[:, None], axis=1)
        feature = choice // (n_rows - 1)
        position = choice % (n_rows - 1)

        goes_left = ranks[feature] <= position[:, None]
        values = columns[feature]
        members = inside[trees]
        left_max = np.where(members & goes_left, values, -np.inf).max(axis=1)
        right_min = np.where(members & ~goes_left, values, np.inf).min(axis=1)
        new_goes_left = x_new[feature] <= 0.5 * (left_max + right_min)
        node[trees] = np.where(goes_left == new_goes_left[:, None], node[trees], 0.0)

    leaf_means = (node @ y) / node.sum(axis=1)
    return float(leaf_means.mean())


def _observation_mask(index: pd.DatetimeIndex) -> np.ndarray:
    weekday = index.day_of_week.to_numpy()
    week = (index.normalize() - pd.to_timedelta(weekday, unit="D")).to_numpy()
    new_week = week[1:] != week[:-1]
    late_week = ~new_week & (weekday[1:] >= 3) & (weekday[:-1] < 3)
    mask = np.zeros(len(index), dtype=bool)
    mask[1:] = new_week | late_week
    return mask


def _forecast_vol(returns: pd.Series, cutoff: pd.Timestamp) -> float | None:
    """Forecast volatility for the next interval, or None if it cannot be made."""
    features = pd.DataFrame({"ret": returns, "abs_ret": returns.abs()})
    for window in STD_WINDOWS:
        features[f"std_{window}"] = returns.rolling(window).std()
    target = (returns ** 2).shift(-1)
    target_date = pd.Series(returns.index, index=returns.index).shift(-1)

    complete = features.notna().all(axis=1)
    eligible = complete & target.notna() & (target_date <= cutoff)
    train = features[eligible].iloc[-TRAIN_ROWS:]
    if len(train) < MIN_TRAIN_ROWS or not bool(complete.iloc[-1]):
        return None

    y = target[train.index].to_numpy(dtype=float) * TARGET_SCALE
    predicted = _forest_predict(
        train.to_numpy(dtype=float), y, features.iloc[-1].to_numpy(dtype=float)
    ) / TARGET_SCALE
    return max(float(np.sqrt(max(predicted, 0.0))), VOL_FLOOR)


def _capped_inverse_vol(vol: np.ndarray) -> np.ndarray:
    inverse = 1.0 / vol
    weight = inverse / inverse.sum()
    capped = np.zeros(len(vol), dtype=bool)
    while bool((weight > CAP + 1e-12).any()):
        over = weight > CAP + 1e-12
        excess = float((weight[over] - CAP).sum())
        weight = np.where(over, CAP, weight)
        capped = capped | over
        free = ~capped
        if not bool(free.any()):
            break
        share = np.where(free, inverse, 0.0)
        weight = weight + excess * share / share.sum()
    return weight


class Strategy(BaseStrategy):
    universe = ["ZN=F", "GC=F", "CL=F"]
    rebalance = "D"
    lookback = 750

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < 2:
            return None
        mask = _observation_mask(prices.index)
        if not mask[-1]:
            return None

        cash = {t: 0.0 for t in self.universe}
        observed = prices.loc[mask]
        today = observed.index[-1]
        quarters = observed.index.to_period("Q")
        previous = observed.index[quarters < quarters[-1]]
        if len(previous) == 0:
            return cash
        cutoff = previous[-1]

        returns: dict[str, pd.Series] = {}
        vols: list[float] = []
        for ticker in self.universe:
            close = observed[ticker]
            close = close[np.isfinite(close) & (close > 0.0)]
            if len(close) < 2 or close.index[-1] != today:
                return cash
            returns[ticker] = np.log(close).diff().iloc[1:]
            vol = _forecast_vol(returns[ticker], cutoff)
            if vol is None:
                return cash
            vols.append(vol)

        recent = pd.DataFrame(returns).dropna().iloc[-CORR_WINDOW:]
        if len(recent) < CORR_WINDOW:
            return cash
        corr = np.nan_to_num(recent.corr().to_numpy(dtype=float, copy=True))
        np.fill_diagonal(corr, 1.0)

        vol_array = np.array(vols)
        weight = _capped_inverse_vol(vol_array)
        covariance = np.outer(vol_array, vol_array) * corr
        value_at_risk = VAR_Z * float(np.sqrt(max(float(weight @ covariance @ weight), 0.0)))
        if value_at_risk > VAR_LIMIT:
            weight = weight * (VAR_LIMIT / value_at_risk)

        return {t: float(w) for t, w in zip(self.universe, weight)}

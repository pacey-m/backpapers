"""Machine forecast disagreement in cryptocurrencies (long low MFD, short high MFD).

Paper: Chu, G., Shen, D. and Zhu, Z. (2026), "Machine Forecast Disagreement in the
Cryptocurrency Market", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109026103408

Rules (meta.json "rules"):
1. Decide at the end of each week (Sunday close) and trade at the next session's close. A coin
   is eligible if its close is at least 0.1 US dollars, its dollar volume on that day is at
   least 100,000 US dollars and it has at least 364 days of price history. Stablecoins are not
   excluded. No market-capitalisation floor.
2. Price characteristics at decision day d (formation week = the 7 days ending on d): log close;
   highest daily close of the week; log days since the coin's first price in our data; returns
   over 1, 2, 3, 4, 8, 16, 32 and 52 weeks, C[d]/C[d-7k]-1; return from d-28 to d-7; return of
   the formation week.
3. Volume and liquidity (dollar volume = Yahoo's volume figure, unit volume = dollar volume /
   close): log mean daily unit volume in the week; that minus the log mean daily unit volume
   over the preceding 84 days; log mean daily dollar volume; log std of daily dollar volume;
   log std of daily closes; Amihud illiquidity (mean |return| / dollar volume) over 1, 3, 6 and
   12 weeks.
4. Weekly risk from daily returns: std in the formation week; largest daily return of the week;
   mean of the weekly largest returns over the 3 weeks before, and over the 5 weeks before;
   largest return / std of the formation week.
5. Over the 90 daily returns d-96 to d-7 (market = equal-weighted mean of all listed coins,
   risk-free rate 0): beta; beta squared; residual std; downside beta and upside beta (market
   below / above its window mean); Scholes-Williams beta (slopes on the previous, same and next
   day, summed, / (1 + 2 x market autocorrelation)); Dimson beta (slopes of one regression on
   offsets -5 to +5); price delay (R2 with lags 0-2 minus R2 with lag 0); return skewness;
   residual skewness; coefficient on the squared market return.
6. These 38 characteristics are ranked each week across eligible coins and mapped to [-1, +1];
   missing = 0. Target: next week's return, winsorised at the 1st and 99th percentiles of the
   week.
7. Training: the last 104 weekly cross-sections whose next-week return is known at the fit
   date, pooled; each needs at least 10 eligible coins, otherwise no position. Re-fit every 12
   weeks on a calendar counted from Sunday 2015-01-04; between fits the latest models forecast
   from the current week's characteristics.
8. 100 investors, each given 24 of the 38 characteristics (fixed seeded draw), each fitting a
   random forest: 2000 trees, maximum depth 3, bootstrap sample of 5% of the rows, each split
   the best squared-error cut among 2 of the 24; minimum leaf 1; split points on 32 equal-width
   bins of [-1, +1].
9. MFD = standard deviation (divide by 100) of the 100 forecasts of a coin's next-week return.
10. With N eligible coins, each extreme decile holds floor(N/10 + 0.5) coins, at least 1; if
    N < 10, cash.
11. Long the lowest-MFD coins (equal weights, +100%), short the highest-MFD coins (equal
    weights, -100%); hold one week. All other coins are zero.

Implementation notes
* d is the decision date (the engine's forced first decision need not be a Sunday).
* Rule 3 takes ctx.bars["volume"] as the dollar volume itself (Yahoo's crypto volume is quoted
  in dollars), so it is not multiplied by the price. Zero volume counts as missing.
* Standard deviations use ddof=1 (MFD uses ddof=0); skewness uses plain central moments.
  Rule 5 needs at least 60 valid returns; leads and lags stay inside the 90-day slice.
* lookback = 1180 days covers the oldest input of any decision: up to 83 days since the fit,
  104 training weeks and 364 days of history before the first of them. The backtest therefore
  starts when the youngest coin has 1180 days of prices (early 2021).
* Coin age: the window does not reach back to every first price. A coin already priced on the
  window's first row is dated from the data's known start: 2015-01-01 for BTC-USD and LTC-USD,
  2017-11-09 for the others (or the window's first day if that is earlier).
* No np.random: draws come from a splitmix64 hash of (seed, investor, fit date, tree level), so
  a fit does not depend on which dates were called before.
* Forests are grown level by level, all 2000 trees together. The latest fit is memoised and
  reused only if its training data are identical, so the memo saves time and never changes a
  result. MFD ties are broken by ticker name.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_PRICE = 0.1
MIN_DOLLAR_VOLUME = 100_000.0
MIN_HISTORY_DAYS = 364
MIN_COINS = 10
TRAIN_WEEKS = 104
REFIT_DAYS = 84
GRID_ANCHOR = "2015-01-04"
LONG_WINDOW_MIN_OBS = 60

INVESTORS = 100
FEATURES = 38
FEATURES_PER_INVESTOR = 24
TREES = 2000
DEPTH = 3
SAMPLE_SHARE = 0.05
CANDIDATES = 2
BINS = 32
SEED = 20260103

PAD_DAYS = 400
EARLY_FIRST_PRICE = {"BTC-USD": "2015-01-01", "LTC-USD": "2015-01-01"}
LATER_FIRST_PRICE = "2017-11-09"

GAMMA = np.uint64(0x9E3779B97F4A7C15)
MIX_1 = np.uint64(0xBF58476D1CE4E5B9)
MIX_2 = np.uint64(0x94D049BB133111EB)


def _day_number(date: str) -> int:
    return int(np.datetime64(date, "D").astype(np.int64))


def _mix(z: np.ndarray) -> np.ndarray:
    """splitmix64 output function on a uint64 array (wraps on overflow)."""
    z = z + GAMMA
    z = (z ^ (z >> np.uint64(30))) * MIX_1
    z = (z ^ (z >> np.uint64(27))) * MIX_2
    return z ^ (z >> np.uint64(31))


def _hash_bits(count: int, *keys: int) -> np.ndarray:
    """``count`` pseudo-random uint64 values determined by ``keys`` alone."""
    state = np.zeros(1, dtype=np.uint64)
    for key in keys:
        state = _mix(state + np.uint64(key))
    return _mix(state + np.arange(count, dtype=np.uint64) * GAMMA)


def _mean(a: np.ndarray) -> np.ndarray:
    ok = np.isfinite(a)
    return np.where(ok, a, 0.0).sum(axis=0) / ok.sum(axis=0)


def _max(a: np.ndarray) -> np.ndarray:
    ok = np.isfinite(a)
    return np.where(ok.any(axis=0), np.where(ok, a, -np.inf).max(axis=0), np.nan)


def _std(a: np.ndarray) -> np.ndarray:
    ok = np.isfinite(a)
    count = ok.sum(axis=0)
    gap = np.where(ok, a - _mean(a), 0.0)
    std = np.sqrt((gap * gap).sum(axis=0) / np.maximum(count - 1, 1))
    std = np.where(_max(a) > -_max(-a), std, 0.0)  # exactly zero for a constant series
    return np.where(count >= 2, std, np.nan)


def _skew(a: np.ndarray) -> np.ndarray:
    gap = a - a.mean(axis=0)
    skew = (gap ** 3).mean(axis=0) / (gap ** 2).mean(axis=0) ** 1.5
    return np.where(a.max(axis=0) > a.min(axis=0), skew, np.nan)


def _slope(y: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Slope of each column of y on x."""
    if len(x) < 2 or x.max() == x.min():
        return np.full(y.shape[1], np.nan)
    gap = x - x.mean()
    return gap @ (y - y.mean(axis=0)) / (gap @ gap)


def _ols(y: np.ndarray, *regressors: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    design = np.column_stack([np.ones(len(y)), *regressors])
    coef = np.linalg.lstsq(design, y, rcond=None)[0]
    return coef, y - design @ coef


def _offsets(valid: np.ndarray, market: np.ndarray, shifts: list[int]) -> tuple[np.ndarray, np.ndarray]:
    """Rows with the coin return and the market at every shift inside the slice."""
    rows = np.arange(max(0, -min(shifts)), len(market) - max(0, max(shifts)))
    lagged = np.column_stack([market[rows + s] for s in shifts])
    keep = valid[rows] & np.isfinite(lagged).all(axis=1)
    return rows[keep], lagged[keep]


def _market_stats(y: np.ndarray, market: np.ndarray) -> np.ndarray:
    """The 11 longer-window characteristics (rule 5), shape (11, coins)."""
    out = np.full((11, y.shape[1]), np.nan)
    market_ok = np.isfinite(market)
    valid = np.isfinite(y) & market_ok[:, None]
    # coins with the same missing days share their regressions
    patterns, group = np.unique(valid, axis=1, return_inverse=True)
    group = group.reshape(-1)
    for g in range(patterns.shape[1]):
        v = patterns[:, g]
        if v.sum() < LONG_WINDOW_MIN_OBS:
            continue
        cols = np.flatnonzero(group == g)
        yv = y[np.ix_(v, cols)]
        mv = market[v]
        out[8, cols] = _skew(yv)
        if mv.max() == mv.min():
            continue

        coef, resid = _ols(yv, mv)
        out[0, cols] = coef[1]
        out[1, cols] = coef[1] ** 2
        out[2, cols] = resid.std(axis=0, ddof=1)
        out[9, cols] = _skew(resid)
        out[10, cols] = _ols(yv, mv, mv ** 2)[0][2]

        mean_market = market[market_ok].mean()
        for row, side in ((3, v & (market < mean_market)), (4, v & (market > mean_market))):
            out[row, cols] = _slope(y[np.ix_(side, cols)], market[side])

        rows, lagged = _offsets(v, market, [-1, 0, 1])
        ys = y[np.ix_(rows, cols)]
        pair = market_ok[:-1] & market_ok[1:]
        rho = np.corrcoef(market[:-1][pair], market[1:][pair])[0, 1]
        slopes = _slope(ys, lagged[:, 0]) + _slope(ys, lagged[:, 1]) + _slope(ys, lagged[:, 2])
        out[5, cols] = slopes / (1.0 + 2.0 * rho)

        rows, lagged = _offsets(v, market, list(range(-5, 6)))
        if len(rows) > 12:
            out[6, cols] = _ols(y[np.ix_(rows, cols)], *lagged.T)[0][1:].sum(axis=0)

        rows, lagged = _offsets(v, market, [0, -1, -2])
        if len(rows) > 4:
            ys = y[np.ix_(rows, cols)]
            ssr_full = (_ols(ys, *lagged.T)[1] ** 2).sum(axis=0)
            ssr_today = (_ols(ys, lagged[:, 0])[1] ** 2).sum(axis=0)
            sst = ((ys - ys.mean(axis=0)) ** 2).sum(axis=0)
            varies = ys.max(axis=0) > ys.min(axis=0)
            out[7, cols] = np.where(varies, (ssr_today - ssr_full) / sst, np.nan)
    return out


def _characteristics(close: np.ndarray, ret: np.ndarray, dvol: np.ndarray, market: np.ndarray,
                     age: np.ndarray, i: int, cols: np.ndarray) -> np.ndarray:
    """Raw characteristics of the coins ``cols`` at row ``i``, shape (coins, 38)."""
    c = close[i - 364:i + 1, cols]  # the last row is day d
    r = ret[i - 364:i + 1, cols]
    dv = dvol[i - 364:i + 1, cols]
    unit = dv / c
    amihud = np.abs(r) / dv

    price = [np.log(c[-1]), _max(c[-7:]), np.log(age[i, cols])]
    price += [c[-1] / c[-1 - 7 * k] - 1.0 for k in (1, 2, 3, 4, 8, 16, 32, 52)]
    price += [c[-8] / c[-29] - 1.0, c[-1] / c[-8] - 1.0]

    log_unit = np.log(_mean(unit[-7:]))
    volume = [log_unit, log_unit - np.log(_mean(unit[-91:-7])), np.log(_mean(dv[-7:])),
              np.log(_std(dv[-7:])), np.log(_std(c[-7:]))]
    volume += [_mean(amihud[-7 * k:]) for k in (1, 3, 6, 12)]

    std = _std(r[-7:])
    largest = _max(r[-7:])
    prior = np.stack([_max(r[-7 * (j + 1):-7 * j]) for j in range(1, 6)])
    risk = [std, largest, _mean(prior[:3]), _mean(prior), largest / std]

    longer = _market_stats(r[-97:-7], market[i - 96:i - 6])  # returns d-96 .. d-7
    return np.vstack([np.stack(price + volume + risk), longer]).T


def _binned_ranks(raw: np.ndarray) -> np.ndarray:
    """Rank across coins into [-1, +1] (missing = 0), then into 32 equal-width bins."""
    x = np.where(np.isfinite(raw), raw, np.nan)
    ranks = pd.DataFrame(x).rank().to_numpy()
    count = np.isfinite(x).sum(axis=0)
    scaled = 2.0 * (ranks - 1.0) / (count - 1.0) - 1.0
    scaled = np.where(np.isfinite(scaled), scaled, 0.0)
    return np.clip(np.floor((scaled + 1.0) * BINS / 2.0), 0, BINS - 1).astype(np.int64)


def _investor_features(investor: int) -> np.ndarray:
    order = np.argsort(_hash_bits(FEATURES, SEED, 1, investor), kind="stable")
    return np.sort(order[:FEATURES_PER_INVESTOR])


def _fit_forest(x: np.ndarray, y: np.ndarray, investor: int, fit_day: int) -> tuple[list, np.ndarray]:
    """Grow all trees of one investor's forest together, level by level."""
    n_rows, n_features = x.shape
    size = max(1, round(SAMPLE_SHARE * n_rows))
    rows = (_hash_bits(TREES * size, SEED, 2, investor, fit_day, 0) % np.uint64(n_rows)).astype(np.int64)
    tree = np.repeat(np.arange(TREES), size)
    target = y[rows]
    flat = x.ravel()
    base = rows * n_features
    node = np.zeros(TREES * size, dtype=np.int64)
    alive = np.ones(TREES, dtype=bool)
    splits = []
    for level in range(DEPTH):
        n_nodes = TREES * 2 ** level
        gid = tree * 2 ** level + node
        bits = _hash_bits(CANDIDATES * n_nodes, SEED, 2, investor, fit_day, level + 1).reshape(n_nodes, CANDIDATES)
        first = (bits[:, 0] % np.uint64(n_features)).astype(np.int64)
        step = 1 + (bits[:, 1] % np.uint64(n_features - 1)).astype(np.int64)
        candidates = np.column_stack([first, (first + step) % n_features])  # two different ones
        scores = np.empty((n_nodes, CANDIDATES, BINS - 1))
        for c in range(CANDIDATES):
            slot = gid * BINS + flat[base + candidates[gid, c]]
            count = np.bincount(slot, minlength=n_nodes * BINS).reshape(n_nodes, BINS).cumsum(axis=1)
            total = np.bincount(slot, weights=target, minlength=n_nodes * BINS).reshape(n_nodes, BINS).cumsum(axis=1)
            left_n, left_sum = count[:, :-1], total[:, :-1]
            right_n, right_sum = count[:, -1:] - left_n, total[:, -1:] - left_sum
            gain = left_sum ** 2 / left_n + right_sum ** 2 / right_n
            scores[:, c] = np.where((left_n > 0) & (right_n > 0), gain, -np.inf)
        scores = scores.reshape(n_nodes, CANDIDATES * (BINS - 1))
        best = scores.argmax(axis=1)
        every = np.arange(n_nodes)
        found = alive & np.isfinite(scores[every, best])
        # a leaf sends everything left, and so do all its descendants
        feature = np.where(found, candidates[every, best // (BINS - 1)], 0)
        threshold = np.where(found, best % (BINS - 1), BINS - 1)
        splits.append((feature, threshold))
        node = 2 * node + (flat[base + feature[gid]] > threshold[gid])
        alive = np.repeat(found, 2)
    n_leaves = TREES * 2 ** DEPTH
    leaf = tree * 2 ** DEPTH + node
    count = np.bincount(leaf, minlength=n_leaves)
    values = np.bincount(leaf, weights=target, minlength=n_leaves) / np.maximum(count, 1)
    return splits, values


def _predict(forest: tuple[list, np.ndarray], x: np.ndarray) -> np.ndarray:
    splits, values = forest
    tree = np.arange(TREES)[:, None]
    coin = np.arange(len(x))[None, :]
    node = np.zeros((TREES, len(x)), dtype=np.int64)
    for level, (feature, threshold) in enumerate(splits):
        gid = tree * 2 ** level + node
        node = 2 * node + (x[coin, feature[gid]] > threshold[gid])
    return values[tree * 2 ** DEPTH + node].mean(axis=0)


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD", "ADA-USD", "XLM-USD",
        "EOS-USD", "TRX-USD", "XMR-USD", "DASH-USD", "ETC-USD", "NEO-USD", "ZEC-USD",
        "DOGE-USD", "BNB-USD", "LINK-USD", "XEM-USD", "QTUM-USD", "WAVES-USD", "BAT-USD",
        "ZRX-USD", "DCR-USD", "LSK-USD", "ZEN-USD", "MANA-USD", "BTG-USD", "DGB-USD",
        "STEEM-USD", "KNC-USD", "GNO-USD", "ARK-USD", "OMG-USD", "MKR-USD", "USDT-USD",
    ]
    rebalance = "W"
    lookback = 1180
    fields = ["volume"]

    #: (fit day, training x, training y, forests) of the latest fit
    _memo: tuple | None = None

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
            return self._portfolio(prices, ctx)

    def _portfolio(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        # daily grid, padded with empty rows so that look-backs never run off the start
        index = pd.date_range(prices.index[0] - pd.Timedelta(days=PAD_DAYS), prices.index[-1], freq="D")
        close = prices.reindex(index=index, columns=self.universe).to_numpy(dtype=float)
        dvol = ctx.bars["volume"].reindex(index=index, columns=self.universe).to_numpy(dtype=float)
        close = np.where(close > 0.0, close, np.nan)
        dvol = np.where(dvol > 0.0, dvol, np.nan)
        days = index.values.astype("datetime64[D]").astype(np.int64)

        priced = np.isfinite(close)
        first_day = days[priced.argmax(axis=0)]
        for j, ticker in enumerate(self.universe):
            if priced[PAD_DAYS, j]:  # older than the window
                known = _day_number(EARLY_FIRST_PRICE.get(ticker, LATER_FIRST_PRICE))
                first_day[j] = min(known, days[PAD_DAYS])
        age = days[:, None] - first_day[None, :]
        eligible = (close >= MIN_PRICE) & (dvol >= MIN_DOLLAR_VOLUME) & (age >= MIN_HISTORY_DAYS)

        last = len(index) - 1
        since_anchor = int(days[last]) - _day_number(GRID_ANCHOR)
        fit_day = since_anchor // REFIT_DAYS * REFIT_DAYS
        fit_row = last - (since_anchor - fit_day)
        weeks = fit_row - 7 * np.arange(TRAIN_WEEKS, 0, -1)
        if weeks[0] < PAD_DAYS or eligible[weeks].sum(axis=1).min() < MIN_COINS:
            return target
        coins = np.flatnonzero(eligible[last])
        if len(coins) < MIN_COINS:
            return target

        ret = np.full(close.shape, np.nan)
        ret[1:] = close[1:] / close[:-1] - 1.0
        market = _mean(ret.T)

        train_x, train_y = [], []
        for i in weeks:
            cols = np.flatnonzero(eligible[i])
            ahead = close[i + 7, cols] / close[i, cols] - 1.0
            known = np.isfinite(ahead)
            if not known.any():
                continue
            x = _binned_ranks(_characteristics(close, ret, dvol, market, age, i, cols))
            low, high = np.percentile(ahead[known], [1.0, 99.0])
            train_x.append(x[known])
            train_y.append(np.clip(ahead[known], low, high))
        x_train = np.vstack(train_x)
        y_train = np.concatenate(train_y)
        x_last = _binned_ranks(_characteristics(close, ret, dvol, market, age, last, coins))

        subsets = [_investor_features(k) for k in range(INVESTORS)]
        memo = self._memo
        if (memo is not None and memo[0] == fit_day and np.array_equal(memo[1], x_train)
                and np.array_equal(memo[2], y_train)):
            forests = memo[3]
        else:
            forests = [_fit_forest(x_train[:, s], y_train, k, fit_day) for k, s in enumerate(subsets)]
            self._memo = (fit_day, x_train, y_train, forests)

        forecasts = np.stack([_predict(forest, x_last[:, s]) for forest, s in zip(forests, subsets)])
        disagreement = forecasts.std(axis=0)

        names = np.array(self.universe)[coins]
        order = np.lexsort((names, disagreement))
        n = max(1, int(math.floor(len(coins) / 10.0 + 0.5)))
        for ticker in names[order[:n]]:
            target[str(ticker)] = 1.0 / n
        for ticker in names[order[-n:]]:
            target[str(ticker)] = -1.0 / n
        return target

"""Machine forecast disagreement in cryptocurrencies (long low-MFD, short high-MFD).

Paper: Chu, G., Shen, D. and Zhu, Z. (2026), "Machine Forecast Disagreement in
the Cryptocurrency Market", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109026103408

Rules (meta.json "rules"):
1. Calendar: crypto daily closes (UTC). Rebalance on the last session of each week.
2. Features, computed for each coin at every weekly decision date t from daily
   closes, with all returns simple: (1) return over the last 7 days; (2) return
   over the last 14 days; (3) return over the last 28 days; (4) return from day
   t-28 to day t-7, which skips the most recent week; (5) standard deviation of
   daily returns over the last 28 days; (6) largest daily return over the last
   28 days; (7) smallest daily return over the last 28 days; (8) return of the
   last day.
3. Standardisation: at each weekly date, rank each feature across the coins that
   have data. Map the ranks linearly to [-0.5, 0.5]. If only one coin has data,
   set its value to 0.
4. Training target: the coin's simple return over the following 7 days, from
   close t to close t+7. It is demeaned across coins at each date, so the models
   forecast relative returns.
5. Training panel: all past weekly dates whose 7-day target is fully known at the
   decision date, i.e. dates at or before t-7 days. Pool all coins with data at
   those dates.
6. Simulated investors: 12 models, made of 4 model types times 3 training
   windows. The windows are the most recent 26, 39 and 52 weekly dates of the
   training panel.
7. Model type 1: pooled OLS with intercept on all 8 features.
8. Model type 2: ridge regression on all 8 features. Center the features and
   target within the training window, use no penalty on the intercept, and set
   lambda = 1.0 times the number of training observations.
9. Model type 3: k-nearest-neighbour regression. Average the targets of the 25
   training observations closest in Euclidean distance on the 8 standardised
   features.
10. Model type 4: OLS with intercept using only the four return features (1),
    (2), (3) and (4).
11. At date t, apply each of the 12 fitted models to each coin's current
    standardised features to get a forecast of its next-week relative return.
12. Machine forecast disagreement (MFD) of each coin = cross-sectional standard
    deviation of its 12 forecasts (population std, ddof=0).
13. Portfolio: sort the coins with valid MFD into terciles. With n coins, each
    extreme group has floor(n/3) coins.
14. Go long the lowest-MFD tercile, equally weighted with a total weight of +0.5.
    Go short the highest-MFD tercile, equally weighted with a total weight of
    -0.5. Coins in the middle get weight 0. Gross exposure is 1.0.
15. If fewer than 6 coins have valid MFD, or the 52-week training window is not
    yet available, hold no positions (all weights 0).
16. Hold the weights until the next weekly rebalance.

Implementation notes
* Prices are reindexed to a full daily calendar and forward-filled for at most
  3 days; longer gaps stay missing, so a coin without a full 28-day history at a
  date (or without its 7-day forward close) is excluded at that date.
* Weekly dates of the training panel are the Sundays (crypto week-ends) in the
  window with date + 7 days <= t. A date counts in the panel only if at least one
  coin has all features and a known target there; with fewer than 52 such dates
  the strategy holds nothing. (The engine's forced first decision may not be a
  Sunday; the same rule applies there.)
* Ranks use pandas' average method: value = (rank - 1) / (n - 1) - 0.5, computed
  among coins with all 8 features at that date. The target is demeaned across
  the coins that are training observations at that date.
* The 28-day standard deviation (feature 5) uses the sample std (ddof=1); only
  its rank matters.
* OLS is solved with numpy.linalg.lstsq, ridge with numpy.linalg.solve. kNN uses
  min(25, N) neighbours, ties broken by panel order with a stable argsort.
* Coins with a non-finite forecast are dropped from the MFD sort. MFD ties are
  broken by alphabetical ticker order (stable sort).
* lookback = 420 days covers 52 weekly training dates ending at least 7 days
  before t, plus the 28-day feature history of the oldest one.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_FEATURES = 8
RETURN_FEATURES = [0, 1, 2, 3]
WINDOWS = [26, 39, 52]
MAX_WINDOW = 52
KNN_K = 25
RIDGE_LAMBDA_PER_OBS = 1.0
TARGET_DAYS = 7
MIN_COINS = 6
SIDE_WEIGHT = 0.5
FFILL_LIMIT = 3


def _feature_panels(p: pd.DataFrame) -> list[pd.DataFrame]:
    r = p.pct_change(fill_method=None)
    return [
        p / p.shift(7) - 1.0,
        p / p.shift(14) - 1.0,
        p / p.shift(28) - 1.0,
        p.shift(7) / p.shift(28) - 1.0,
        r.rolling(28).std(),
        r.rolling(28).max(),
        r.rolling(28).min(),
        r,
    ]


def _standardised(feats: list[pd.DataFrame], d: pd.Timestamp) -> pd.DataFrame:
    """Rank-standardised features (coins x 8) of the coins with all features at d."""
    f = pd.DataFrame({i: feats[i].loc[d] for i in range(N_FEATURES)})
    f = f.replace([np.inf, -np.inf], np.nan).dropna(how="any")
    n = len(f)
    if n == 0:
        return f
    if n == 1:
        return f * 0.0
    return (f.rank(method="average") - 1.0) / (n - 1) - 0.5


def _ols(x: np.ndarray, y: np.ndarray, x_now: np.ndarray) -> np.ndarray:
    a = np.column_stack([np.ones(len(x)), x])
    beta = np.linalg.lstsq(a, y, rcond=None)[0]
    return np.column_stack([np.ones(len(x_now)), x_now]) @ beta


def _ridge(x: np.ndarray, y: np.ndarray, x_now: np.ndarray) -> np.ndarray:
    xm = x.mean(axis=0)
    ym = float(y.mean())
    xc = x - xm
    yc = y - ym
    lam = RIDGE_LAMBDA_PER_OBS * len(x)
    beta = np.linalg.solve(xc.T @ xc + lam * np.eye(x.shape[1]), xc.T @ yc)
    return ym + (x_now - xm) @ beta


def _knn(x: np.ndarray, y: np.ndarray, x_now: np.ndarray) -> np.ndarray:
    k = min(KNN_K, len(x))
    out = np.empty(len(x_now))
    for i in range(len(x_now)):
        dist = np.sqrt(((x - x_now[i]) ** 2).sum(axis=1))
        nearest = np.argsort(dist, kind="stable")[:k]
        out[i] = float(y[nearest].mean())
    return out


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD", "ADA-USD",
        "XLM-USD", "EOS-USD", "TRX-USD", "XMR-USD", "DASH-USD", "ETC-USD",
        "NEO-USD", "ZEC-USD", "DOGE-USD", "BNB-USD", "LINK-USD",
    ]
    rebalance = "W"
    lookback = 420

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {tk: 0.0 for tk in self.universe}
        days = pd.date_range(prices.index[0], prices.index[-1], freq="D")
        p = prices.reindex(days).ffill(limit=FFILL_LIMIT)
        t = days[-1]
        feats = _feature_panels(p)
        target = p.shift(-TARGET_DAYS) / p - 1.0

        # Training panel: Sundays at or before t - 7 days with observations.
        cutoff = t - pd.Timedelta(days=TARGET_DAYS)
        sundays = [d for d in days[days.day_of_week == 6] if d <= cutoff]
        panel: list[tuple[np.ndarray, np.ndarray]] = []
        for d in sundays:
            z = _standardised(feats, d)
            if z.empty:
                continue
            y = target.loc[d].reindex(z.index).replace([np.inf, -np.inf], np.nan).dropna()
            if y.empty:
                continue
            panel.append((z.loc[y.index].to_numpy(dtype=float),
                          (y - y.mean()).to_numpy(dtype=float)))
        if len(panel) < MAX_WINDOW:
            return flat

        z_now = _standardised(feats, t)
        if len(z_now) < MIN_COINS:
            return flat
        x_now = z_now.to_numpy(dtype=float)

        forecasts = []
        for w in WINDOWS:
            chunk = panel[-w:]
            x = np.vstack([c[0] for c in chunk])
            y = np.concatenate([c[1] for c in chunk])
            ok = np.isfinite(x).all(axis=1) & np.isfinite(y)
            x, y = x[ok], y[ok]
            if len(x) == 0:
                return flat
            forecasts.append(_ols(x, y, x_now))
            forecasts.append(_ridge(x, y, x_now))
            forecasts.append(_knn(x, y, x_now))
            forecasts.append(_ols(x[:, RETURN_FEATURES], y, x_now[:, RETURN_FEATURES]))
        fc = np.column_stack(forecasts)
        valid = np.isfinite(fc).all(axis=1)
        mfd = pd.Series(np.where(valid, fc.std(axis=1, ddof=0), np.nan), index=z_now.index)
        mfd = mfd.dropna().sort_index()
        n = len(mfd)
        if n < MIN_COINS:
            return flat

        ordered = list(mfd.sort_values(kind="stable").index)
        g = n // 3
        out = dict(flat)
        for tk in ordered[:g]:
            out[str(tk)] = SIDE_WEIGHT / g
        for tk in ordered[-g:]:
            out[str(tk)] = -SIDE_WEIGHT / g
        return out

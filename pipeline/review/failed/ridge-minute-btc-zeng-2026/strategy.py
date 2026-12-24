"""Ridge 15-minute Bitcoin return forecast (sign rule).

Paper: Zeng, G. (2026), "Statistically Detectable, Economically Small: A
Pre-Registered Out-of-Sample Test of Minute-Level Bitcoin Return
Predictability", Zenodo. doi:10.5281/zenodo.24330978

Rules (meta.json "rules"):
1. Use 15-minute BTC-USD bars built from 1-minute data (UTC). Decide at every
   quarter hour (00:15, 00:30, ..., 24:00 UTC, i.e. 96 decisions a day); orders
   fill one minute later.
2. Features at each decision (14, all computed from bars up to and including
   the decision bar): (1-6) log returns over the last 1, 2, 4, 8, 16 and 96
   bars; (7) 15-minute bar return from the minute data's last 5 minutes;
   (8) realised volatility over the last 4 bars; (9) realised volatility over
   the last 32 bars; (10) ratio of the last bar's volume to its 96-bar average,
   minus 1; (11) last bar's (close-low)/(high-low) minus 0.5; (12) last bar's
   (high-low)/close; (13) sin of the time of day (2*pi*minute/1440); (14) cos
   of the same. Standardise each feature using the training window's mean and
   standard deviation.
3. Target: the log return of the next 15-minute bar (aligned to the one-minute
   fill delay, i.e. close of the decision bar+1 minute to close+16 minutes if
   available, otherwise the next bar's close-to-close return).
4. Fit a Ridge regression (penalty lambda = 1000 on standardised features,
   intercept unpenalised) on all earlier decision points available in the
   history window, using only targets that were fully realised before the
   decision time. Refit once per day at 00:15 UTC and reuse the coefficients
   through the day.
5. Forecast = fitted prediction. If forecast > 0, target weight +1.0 in
   BTC-USD; if forecast < 0, target weight -1.0. Never use leverage beyond 1x.
   Hold the position until the next decision.
6. No position until at least 30 days of training bars exist.

Implementation notes
* History limit: Coinbase minute data starts 2017-12-01 and the engine needs
  the full lookback before its first decision (late December 2017), so the
  window can hold only about 31 days of minutes. "Expanding up to the maximum
  history provided" therefore means a training window of the 30 days of bars
  before the refit time F (the most that fits inside the window at every
  decision of the day, including 24:00). Rule 6 is read as: those 30 days of
  training bars must exist (the minute data covers the start of the 30-day
  window), otherwise flat. The first ~day of the training data is used up as
  feature warm-up (96-bar features), so the regression rows are those decision
  points whose features can be computed from the 30 days of training bars.
* Data: 1-minute bars (high, low, close, volume), indexed by bar end time. A
  15-minute bar ending at E aggregates the minute bars ending in (E-15m, E]
  (high = max, low = min, close = last, volume = sum). Missing 15-minute bars
  are filled on a complete grid with the previous close (high = low = close,
  volume 0) so "the last k bars" always means k quarter hours.
* Feature 7 is read as the log return over the last 5 minutes of the decision
  bar: last close in (E-5m, E] over last close in (E-10m, E-5m] (forward
  filled). Realised volatility is sqrt of the sum of squared 15-minute log
  returns (no annualisation; standardisation removes the scale).
  (high-low) = 0 gives feature 11 = 0; a zero 96-bar average volume makes
  feature 10 missing and the row is skipped.
* Stateless daily refit: at every decision the coefficients are recomputed from
  exactly the training data as of that day's 00:15 UTC refit time F (minute
  data in (F - 30 days, F]), so they are identical at every decision of the
  day. The 24:00 decision belongs to the day it closes. A training row is used
  only if its target end (E + 16 min, conservative even for the close-to-close
  fallback) is at or before F.
* Ridge: features standardised with training mean/std (ddof 0; a zero std is
  set to 1), y centred so the intercept (= mean y) is unpenalised;
  beta = (Z'Z + 1000 I)^-1 Z'y_c.
* Training data not covering 30 days (or too few usable rows to fit): flat
  (close any position). A missing/non-finite current feature or a forecast of
  exactly 0: no change.
* If the current position already has the forecast's sign it is kept as is
  (no resizing of drift), which is "hold until the next decision".
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
BAR = "15min"
BARS_PER_DAY = 96
RET_LAGS = (1, 2, 4, 8, 16, 96)
LAMBDA = 1000.0
TRAIN_DAYS = 30
N_FEATURES = 14
# 30 days + 23h45m (span from F - 30d to the 24:00 decision) + 10 min margin;
# fits inside the minute data available before the first decision.
LOOKBACK_MINUTES = TRAIN_DAYS * 1440 + 23 * 60 + 45 + 10

DECISION_TIMES = [f"{m // 60:02d}:{m % 60:02d}" for m in range(15, 1440, 15)] + ["close"]


def _align_time(t: pd.Timestamp | None, idx: pd.DatetimeIndex) -> pd.Timestamp:
    if t is None:
        return idx[-1]
    t = pd.Timestamp(t)
    if idx.tz is not None and t.tzinfo is None:
        return t.tz_localize(idx.tz)
    if idx.tz is None and t.tzinfo is not None:
        return t.tz_convert("UTC").tz_localize(None)
    if idx.tz is not None:
        return t.tz_convert(idx.tz)
    return t


def _features(minute: pd.DataFrame):
    """15-minute bar grid, feature matrix (n x 14) and target vector (n)."""
    bars = minute.groupby(minute.index.ceil(BAR)).agg(
        h=("h", "max"), l=("l", "min"), c=("c", "last"), v=("v", "sum"))
    if len(bars) < 2:
        return None
    grid = pd.date_range(bars.index[0], bars.index[-1], freq=BAR)
    bars = bars.reindex(grid)
    c_raw = bars["c"]
    c = c_raw.ffill()
    h = bars["h"].fillna(c)
    lo = bars["l"].fillna(c)
    v = bars["v"].fillna(0.0)

    lc = np.log(c)
    r1 = lc.diff()
    feats = {f"ret{k}": lc - lc.shift(k) for k in RET_LAGS}

    five = pd.Timedelta(minutes=5)
    c5 = minute["c"].groupby(minute.index.ceil("5min")).last()
    grid5 = pd.date_range(grid[0] - 2 * five, grid[-1], freq="5min")
    c5f = c5.reindex(grid5).ffill()
    feats["ret5m"] = pd.Series(
        np.log(c5f.reindex(grid).to_numpy()) - np.log(c5f.reindex(grid - five).to_numpy()),
        index=grid)

    feats["rv4"] = np.sqrt((r1 ** 2).rolling(4).sum())
    feats["rv32"] = np.sqrt((r1 ** 2).rolling(32).sum())
    vmean = v.rolling(BARS_PER_DAY).mean()
    feats["vratio"] = (v / vmean.where(vmean > 0)) - 1.0
    rng = h - lo
    feats["clv"] = ((c - lo) / rng.where(rng > 0) - 0.5).fillna(0.0).where(c.notna())
    feats["hlc"] = rng / c
    mins = np.asarray(grid.hour * 60 + grid.minute, dtype=float)
    feats["sin"] = pd.Series(np.sin(2.0 * np.pi * mins / 1440.0), index=grid)
    feats["cos"] = pd.Series(np.cos(2.0 * np.pi * mins / 1440.0), index=grid)
    X = pd.DataFrame(feats, index=grid).to_numpy(dtype=float)

    mc = minute["c"]
    y_fill = (np.log(mc.reindex(grid + pd.Timedelta(minutes=16)).to_numpy())
              - np.log(mc.reindex(grid + pd.Timedelta(minutes=1)).to_numpy()))
    lc_raw = np.log(c_raw)
    y_bar = (lc_raw.shift(-1) - lc_raw).to_numpy()
    y = np.where(np.isfinite(y_fill), y_fill, y_bar)
    return grid, X, y


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    lookback = LOOKBACK_MINUTES
    decision_times = DECISION_TIMES
    bar = "1Min"
    fields = ["high", "low", "close", "volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        flat = None if not ctx.holdings.get(TICKER) else {TICKER: 0.0}
        if len(prices) == 0:
            return flat
        idx = pd.DatetimeIndex(prices.index)
        t = _align_time(ctx.time, idx)
        q = pd.Timedelta(minutes=15)
        refit = (t - q).floor("D") + q
        train_start = refit - pd.Timedelta(days=TRAIN_DAYS)

        minute = pd.DataFrame({
            "h": prices["high"][TICKER].to_numpy(dtype=float),
            "l": prices["low"][TICKER].to_numpy(dtype=float),
            "c": prices["close"][TICKER].to_numpy(dtype=float),
            "v": prices["volume"][TICKER].to_numpy(dtype=float),
        }, index=idx)
        minute = minute[(minute.index <= t) & minute["c"].notna()]
        if len(minute) == 0:
            return flat

        # Training data: the 30 days of bars before the refit time (same at every decision of the day).
        train_min = minute[(minute.index > train_start) & (minute.index <= refit)]
        if len(train_min) == 0 or train_min.index[0] > train_start + q:
            return flat
        tr = _features(train_min)
        if tr is None:
            return flat
        grid_tr, X_all, y_all = tr
        mask = ((grid_tr + pd.Timedelta(minutes=16) <= refit)
                & np.isfinite(X_all).all(axis=1) & np.isfinite(y_all))
        if int(mask.sum()) <= N_FEATURES:
            return flat

        Xtr, ytr = X_all[mask], y_all[mask]
        mu = Xtr.mean(axis=0)
        sd = Xtr.std(axis=0)
        sd = np.where(sd > 0, sd, 1.0)
        Z = (Xtr - mu) / sd
        y_mean = float(ytr.mean())
        A = Z.T @ Z + LAMBDA * np.eye(Z.shape[1])
        beta = np.linalg.solve(A, Z.T @ (ytr - y_mean))

        # Current features from the full window up to the decision bar.
        cur = _features(minute)
        if cur is None:
            return None
        grid, X, _ = cur
        if grid[-1] != t.floor(BAR):
            return None
        x = X[-1]
        if not np.isfinite(x).all():
            return None
        forecast = y_mean + float(((x - mu) / sd) @ beta)
        if not np.isfinite(forecast) or forecast == 0.0:
            return None

        target = 1.0 if forecast > 0 else -1.0
        held = float(ctx.holdings.get(TICKER, 0.0))
        if held * target > 0:
            return None
        return {TICKER: target}

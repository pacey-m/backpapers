"""Ridge forecast of 15-minute Bitcoin returns.

Paper: Zeng, G. (2026), "Statistically Detectable, Economically Small: A
Pre-Registered Out-of-Sample Test of Minute-Level Bitcoin Return
Predictability", Zenodo. doi:10.5281/zenodo.24330978

Rules (meta.json "rules"):
1. Use 15-minute bars built from BTC-USD 1-minute bars (open, high, low, close,
   volume). Decisions are made at every 15-minute boundary in UTC (00:15, 00:30,
   ..., 23:45 and 'close'); each order fills one minute later.
2. Target of the regression: the log return of the next 15-minute bar.
3. Features, all computed only from data up to the decision time (14 features):
   log returns of the last 1, 2, 4, 8, 16, 32 and 96 bars (7 features);
   realised volatility (standard deviation of 1-bar returns) over the last 8,
   32 and 96 bars (3 features); the last bar's (high-low)/close range; the last
   bar's close position within its high-low range, minus 0.5; the ratio of the
   last bar's volume to its 96-bar average volume, minus 1; and the signed
   volume of the last bar (sign of its return times that volume ratio).
   Standardise each feature using the training sample's mean and standard
   deviation.
4. Model: ridge regression (intercept, penalty lambda = 10 on standardised
   features) fitted on all complete (features, next-bar return) pairs available
   in the history window supplied to the strategy, using only pairs whose target
   bar has completely finished before the decision time. Refit once per day at
   the first decision of the UTC day and reuse the coefficients for the other
   decisions of that day. If fewer than 2000 training pairs are available, hold
   no position.
5. Signal: forecast = fitted prediction for the next 15-minute return at the
   decision time. If forecast > 0 target weight +1.0 BTC-USD; if forecast < 0
   target weight -1.0. Never use leverage above 1.
6. Positions are re-evaluated every 15 minutes; hold until the next decision.
   There is no stop-loss. Cash earns nothing.

Implementation notes
* The engine supplies 15-minute bars directly (bar = "15Min", indexed by bar end
  time, UTC), which are the 1-minute bars aggregated on UTC quarter-hours.
  Features are computed on consecutive rows; a missing bar in the data is not
  filled in.
* "Refit once per day" without keeping state: the model of a UTC day is always
  fitted on the window the strategy saw at that day's first decision (00:15),
  i.e. the last TRAIN_BARS bars ending at or before 00:15. lookback leaves room
  for the rest of the day's bars, so every decision of the day rebuilds exactly
  the same training set and coefficients. The 'close' decision (24:00) belongs
  to the day that is closing. Every training target ends at or before 00:15 of
  that day, hence before the decision time.
* Ridge: closed form on standardised features (population std of the training
  sample); the intercept is the training mean of the target and is not
  penalised; lambda = 10 multiplies the sum of squared coefficients against the
  sum (not mean) of squared errors. A feature with zero training std is set to 0.
* Realised volatility uses the sample std (ddof=1) of 1-bar log returns. The
  close position is 0 (i.e. 0.5 - 0.5) when high == low. "Signed volume" is the
  sign of the last 1-bar log return times the raw volume ratio (volume / 96-bar
  average volume, without the minus 1).
* If the current features are not computable, or fewer than 2000 pairs exist,
  or the forecast is exactly 0, the position is flat.
* A position already on the side of the signal (and at most 100% of NAV in
  absolute value) is kept untouched (None) instead of being re-traded to exactly
  +/-1.0; a short that drifts above 100% of NAV is cut back to -1.0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
RET_LAGS = (1, 2, 4, 8, 16, 32, 96)
VOL_WINDOWS = (8, 32, 96)
VOLUME_WINDOW = 96
RIDGE_LAMBDA = 10.0
MIN_PAIRS = 2000
TRAIN_BARS = 2400              # bars in the window seen at the day's first decision
LOOKBACK = TRAIN_BARS + 100    # room for the 95 later bars of the same UTC day
FIRST_DECISION = pd.Timedelta(minutes=15)
WEIGHT = 1.0

DECISION_TIMES = [
    f"{m // 60:02d}:{m % 60:02d}" for m in range(15, 24 * 60, 15)
] + ["close"]


def _features(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """14 causal features per bar, and the next bar's log return (target)."""
    o = df["open"][TICKER].astype(float)  # noqa: F841 (open is fetched but unused)
    h = df["high"][TICKER].astype(float)
    l = df["low"][TICKER].astype(float)
    c = df["close"][TICKER].astype(float)
    v = df["volume"][TICKER].astype(float)
    logc = np.log(c.where(c > 0))
    r1 = logc.diff()

    feats = {}
    for k in RET_LAGS:
        feats[f"ret_{k}"] = logc - logc.shift(k)
    for w in VOL_WINDOWS:
        feats[f"vol_{w}"] = r1.rolling(w).std()
    span = h - l
    feats["range"] = span / c
    pos = ((c - l) / span.where(span > 0)).fillna(0.5)
    feats["close_pos"] = pos.where(c.notna() & span.notna()) - 0.5
    avg_v = v.rolling(VOLUME_WINDOW).mean()
    ratio = v / avg_v.where(avg_v > 0)
    feats["vol_ratio"] = ratio - 1.0
    feats["signed_vol"] = np.sign(r1) * ratio

    X = pd.DataFrame(feats, index=df.index).replace([np.inf, -np.inf], np.nan)
    y = r1.shift(-1)
    return X, y


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    lookback = LOOKBACK
    decision_times = DECISION_TIMES
    bar = "15Min"
    fields = ["open", "high", "low", "close", "volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        flat = {TICKER: 0.0}
        if len(prices) == 0:
            return flat
        idx = prices.index

        # Decision time on the index's time zone.
        now = ctx.time if ctx.time is not None else idx[-1]
        now = pd.Timestamp(now)
        if idx.tz is not None:
            now = now.tz_localize(idx.tz) if now.tzinfo is None else now.tz_convert(idx.tz)
        elif now.tzinfo is not None:
            now = now.tz_convert("UTC").tz_localize(None)

        # UTC day of this decision ('close' at 24:00 belongs to the closing day).
        day_start = (now - pd.Timedelta(minutes=1)).normalize()
        cutoff = day_start + FIRST_DECISION

        # Training window = the window seen at the day's first decision.
        train_df = prices.loc[idx <= cutoff].iloc[-TRAIN_BARS:]
        X_tr, y_tr = _features(train_df)
        ok = X_tr.notna().all(axis=1) & y_tr.notna() & np.isfinite(y_tr)
        X_tr, y_tr = X_tr.loc[ok], y_tr.loc[ok]
        if len(X_tr) < MIN_PAIRS:
            return flat

        Xa = X_tr.to_numpy(dtype=float)
        ya = y_tr.to_numpy(dtype=float)
        mu = Xa.mean(axis=0)
        sd = Xa.std(axis=0)
        safe_sd = np.where(sd > 0, sd, 1.0)
        Z = np.where(sd > 0, (Xa - mu) / safe_sd, 0.0)
        intercept = float(ya.mean())
        A = Z.T @ Z + RIDGE_LAMBDA * np.eye(Z.shape[1])
        beta = np.linalg.solve(A, Z.T @ (ya - intercept))

        # Features at the decision time (latest completed bar).
        X_now, _ = _features(prices)
        x = X_now.iloc[-1].to_numpy(dtype=float)
        if not np.all(np.isfinite(x)):
            return flat
        z = np.where(sd > 0, (x - mu) / safe_sd, 0.0)
        forecast = intercept + float(z @ beta)
        if not np.isfinite(forecast) or forecast == 0.0:
            return flat

        target = WEIGHT if forecast > 0 else -WEIGHT
        held = float(ctx.holdings.get(TICKER, 0.0))
        if held != 0.0 and np.sign(held) == np.sign(target) and abs(held) <= WEIGHT:
            return {TICKER: None}
        return {TICKER: float(target)}

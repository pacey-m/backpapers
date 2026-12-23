"""Blended univariate prediction timing of Bitcoin vs cash.

Paper: Shelton, A. (2024), "Bitcoin Return Prediction: Is It Possible via
Stock-to-Flow, Metcalfe's Law, Technical Analysis, or Market Sentiment?",
Journal of Risk and Financial Management 17(10), 443. doi:10.3390/jrfm17100443

Rules (meta.json "rules"):
1. Universe: BTC-USD only; the remainder of NAV is cash, which earns nothing.
   Rebalance on the last UTC day of each month; weights are fractions of NAV and
   never negative.
2. At each decision date t, build daily predictors for every day s in the
   available window (about 700 days). The predictors are: (a) the 30-day
   trailing return; (b) the close relative to its 50-day SMA, i.e.
   close/SMA50 - 1; (c) the same for the 100-day SMA; (d) the same for the
   200-day SMA; (e) the 14-day RSI computed on daily closes with simple averages
   of gains and losses. The 200-day SMA needs 200 days of warm-up.
3. The target for day s is the forward 30-day return close[s+30]/close[s] - 1.
   Use only days s with s+30 <= t, so there is no look-ahead.
4. For each predictor k, fit a univariate OLS regression of the target on the
   predictor over those days. Compute its R-squared, floored at 0, as its weight
   w_k. If all weights are 0, set the Bitcoin weight to 0.5.
5. For each of the last 365 days up to t (including t), compute the blended
   prediction as sum(w_k * (a_k + b_k * x_k)) / sum(w_k), using the predictors'
   values on that day and the regressions fitted on the data available at t.
6. Compute the percentile rank (0 to 1) of today's blended prediction among
   those 365 daily blended predictions.
7. Target Bitcoin weight = alpha + 2*(rank - 0.5)*(1 - alpha) with alpha = 0.5
   and leverage 1, which simplifies to weight = rank. Clip to [0, 1].
   Cash = 1 - weight.
8. Warm-up: if fewer than about 600 days of history are available, hold no
   position.

Implementation notes
* lookback = 700 calendar days (crypto calendar: one row per UTC day).
* Predictors use rolling means over the whole window. Training rows are the days
  where all five predictors and the forward 30-day target are defined (the
  target is NaN for the last 30 days, so s + 30 <= t holds automatically).
* OLS in closed form: b = cov(x, y) / var(x), a = mean(y) - b * mean(x),
  R-squared = corr(x, y)^2. A predictor with zero variance gets weight 0.
* RSI = 100 - 100 / (1 + avg_gain / avg_loss) with 14-day simple averages; when
  the average loss is 0 the RSI is 100 (50 if both averages are 0).
* Percentile rank = fraction of the last 365 blended predictions (days where all
  predictors are defined) that are <= today's prediction.
* "About 600 days" is read as at least 600 priced days in the window; if there are
  fewer than 2 training rows, all weights are treated as 0 (weight 0.5).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
RET_DAYS = 30
SMA_WINDOWS = (50, 100, 200)
RSI_DAYS = 14
HORIZON = 30
RANK_DAYS = 365
MIN_HISTORY = 600
ALPHA = 0.5
LEVERAGE = 1.0


def _predictors(close: pd.Series) -> pd.DataFrame:
    cols = {"ret30": close / close.shift(RET_DAYS) - 1.0}
    for n in SMA_WINDOWS:
        cols[f"sma{n}"] = close / close.rolling(n).mean() - 1.0
    diff = close.diff()
    avg_gain = diff.clip(lower=0.0).rolling(RSI_DAYS).mean()
    avg_loss = (-diff.clip(upper=0.0)).rolling(RSI_DAYS).mean()
    rs = avg_gain / avg_loss.where(avg_loss > 0.0)
    rsi = 100.0 - 100.0 / (1.0 + rs)
    rsi = rsi.where(avg_loss > 0.0, np.where(avg_gain > 0.0, 100.0, 50.0))
    rsi = rsi.where(avg_gain.notna() & avg_loss.notna())
    cols["rsi14"] = rsi
    return pd.DataFrame(cols, index=close.index)


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        if len(close) < MIN_HISTORY:
            return {TICKER: 0.0}

        x = _predictors(close)
        target = close.shift(-HORIZON) / close - 1.0
        train = x.assign(_y=target).dropna()

        fits = {}
        if len(train) >= 2:
            y = train["_y"].to_numpy(dtype=float)
            for k in x.columns:
                xk = train[k].to_numpy(dtype=float)
                xc, yc = xk - xk.mean(), y - y.mean()
                sxx, syy = float((xc * xc).sum()), float((yc * yc).sum())
                if sxx <= 0.0 or syy <= 0.0:
                    continue
                sxy = float((xc * yc).sum())
                b = sxy / sxx
                a = float(y.mean()) - b * float(xk.mean())
                r2 = max(sxy * sxy / (sxx * syy), 0.0)
                if np.isfinite(r2) and r2 > 0.0:
                    fits[k] = (a, b, r2)

        if not fits:
            return {TICKER: 0.5}

        recent = x.iloc[-RANK_DAYS:]
        total_w = sum(w for _, _, w in fits.values())
        blend = sum(w * (a + b * recent[k]) for k, (a, b, w) in fits.items()) / total_w
        today = blend.iloc[-1]
        blend = blend.dropna()
        if not np.isfinite(today) or len(blend) == 0:
            return {TICKER: 0.0}

        rank = float((blend <= today).mean())
        weight = ALPHA + 2.0 * (rank - 0.5) * (1.0 - ALPHA) * LEVERAGE
        return {TICKER: float(min(max(weight, 0.0), 1.0))}

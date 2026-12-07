"""Component-based forecast combination for market timing.

Paper: Khmarskyi, V. (2026), "Component-Based Machine Learning Forecasting of
the Market Risk Premium", SSRN working paper. doi:10.2139/ssrn.7687839

Rules (meta.json "rules"):
1. Decisions are made on the last session of each month; the only traded asset
   is SPY, and the nine sector ETFs XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY
   always have weight 0.
2. Sample month-end closes (last session of each calendar month) from all
   available history (up to about 700 sessions).
3. For each sector ETF i and each month-end t, compute four features: (a) the
   1-month return, close(t)/close(t-1 month-end) - 1; (b) the 3-month return,
   close(t)/close(t-3 month-ends) - 1; (c) the realised volatility, the standard
   deviation of daily returns over the 21 sessions ending at t; (d) the
   cross-sectional dispersion, the standard deviation across the nine sectors
   of their 1-month returns at t (the same value for every sector).
4. Training target for sector i at month-end t: its next-month return,
   close(t+1)/close(t) - 1. Use every past month-end t where all four features
   and the target are known; the target must be fully realised by the current
   decision date.
5. For each sector separately, fit a ridge regression of the target on the four
   features. Standardise each feature to zero mean and unit variance using the
   training sample, and demean the target (the intercept is unpenalised). Use
   penalty lambda = number of training observations, so the problem minimises
   sum of squared errors + lambda * sum(b^2) on the standardised features.
6. Apply the fitted model to the current month-end features (standardised with
   the training means and standard deviations) to get sector i's forecast of
   next month's return.
7. Market forecast = equal-weighted average of the nine sector forecasts.
8. Risk estimate = variance of SPY's daily returns over the last 252 sessions,
   multiplied by 21 to get a monthly variance.
9. SPY weight = market forecast / (3 * monthly variance), clipped to the range
   [0, 1.5]. Any capital not invested stays in cash, which earns nothing.
10. If fewer than 18 training observations are available, hold SPY at weight 1.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date (last row) is the current month-end and is used only for
  prediction, never as a training row (its target is unknown). The engine's
  forced first decision is not a month-end; its latest close stands in.
* Standard deviations of daily returns (feature c), of the cross-section
  (feature d) and the SPY variance use the sample (ddof=1) convention; the
  feature standardisation in rule 5 uses the training sample's population
  standard deviation (ddof=0), so standardised features have exactly unit
  variance. A feature with zero training standard deviation standardises to 0.
* Closed-form ridge: b = (X'X + n I)^-1 X'(y - mean(y)), forecast =
  mean(y) + x_current @ b.
* If a sector's current features cannot be computed (should not happen with
  complete data), the fallback of rule 10 (SPY weight 1) is used. If SPY's
  variance is zero or NaN, the SPY weight is 1.
* lookback = 700 sessions (about 33 month-ends, about 29 training rows).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
VOL_WINDOW = 21
RISK_WINDOW = 252
MONTH_SESSIONS = 21
RISK_AVERSION = 3.0
MIN_WEIGHT = 0.0
MAX_WEIGHT = 1.5
MIN_TRAIN = 18
FALLBACK_WEIGHT = 1.0


def _ridge_forecast(feats: np.ndarray, target: np.ndarray, current: np.ndarray) -> float:
    """Ridge with lambda = n on standardised features and demeaned target."""
    n = feats.shape[0]
    mean = feats.mean(axis=0)
    std = feats.std(axis=0, ddof=0)
    safe = np.where(std > 0.0, std, 1.0)
    x = np.where(std > 0.0, (feats - mean) / safe, 0.0)
    x_cur = np.where(std > 0.0, (current - mean) / safe, 0.0)
    y_mean = float(target.mean())
    y = target - y_mean
    a = x.T @ x + float(n) * np.eye(x.shape[1])
    b = np.linalg.solve(a, x.T @ y)
    return y_mean + float(x_cur @ b)


class Strategy(BaseStrategy):
    universe = [MARKET] + SECTORS
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}

        dates = pd.Series(prices.index, index=prices.index)
        me_dates = pd.DatetimeIndex(dates.groupby(prices.index.to_period("M")).last().to_numpy())
        sec = prices[SECTORS]
        me = sec.loc[me_dates]

        r1 = me / me.shift(1) - 1.0
        r3 = me / me.shift(3) - 1.0
        vol = sec.pct_change().rolling(VOL_WINDOW).std().loc[me_dates]
        disp = r1.std(axis=1)
        target = me.shift(-1) / me - 1.0

        forecasts = []
        n_train_min = None
        for s in SECTORS:
            feats = pd.DataFrame(
                {"r1": r1[s], "r3": r3[s], "vol": vol[s], "disp": disp},
                index=me_dates,
            )
            current = feats.iloc[-1]
            train_x = feats.iloc[:-1]
            train_y = target[s].iloc[:-1]
            mask = train_x.notna().all(axis=1) & train_y.notna()
            n = int(mask.sum())
            n_train_min = n if n_train_min is None else min(n_train_min, n)
            if n < MIN_TRAIN or current.isna().any():
                out[MARKET] = FALLBACK_WEIGHT
                return out
            forecasts.append(
                _ridge_forecast(
                    train_x[mask].to_numpy(dtype=float),
                    train_y[mask].to_numpy(dtype=float),
                    current.to_numpy(dtype=float),
                )
            )

        market_forecast = float(np.mean(forecasts))

        spy_ret = prices[MARKET].pct_change().iloc[-RISK_WINDOW:]
        monthly_var = float(spy_ret.var()) * MONTH_SESSIONS
        if not np.isfinite(monthly_var) or monthly_var <= 0.0 or not np.isfinite(market_forecast):
            out[MARKET] = FALLBACK_WEIGHT
            return out

        w = market_forecast / (RISK_AVERSION * monthly_var)
        out[MARKET] = float(min(max(w, MIN_WEIGHT), MAX_WEIGHT))
        return out

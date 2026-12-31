"""Iterated combination timing of corporate bond portfolios.

Paper: Lin, H., Wu, C. and Zhou, G. (2018), "Forecasting Corporate Bond Returns
with a Large Set of Predictors: An Iterated Combination Approach", Management
Science. doi:10.1287/mnsc.2017.2734

Rules (meta.json "rules"):
1. Run the whole procedure separately for each of five corporate bond
   portfolios: LQD, HYG, IGSB, IGIB and IGLB. Decide on the last session of each
   month; each portfolio gets its own forecast and position.
2. Build month-end series from all the history available on the decision date,
   using the last close of each month. For each ETF, the target is its monthly
   log return minus the riskless return of that month, taken as the ^IRX close
   at the previous month-end divided by 1200. Use non-overlapping months and a
   one-month forecast horizon.
3. At each month-end compute seven predictors. Stock market: (a) the sum of
   squared daily simple returns of ^GSPC within the month; (b) the month's log
   return of ^GSPC. Treasury market: (c) the bill yield, ^IRX/100; (d) the long
   yield, ^TYX/100; (e) the month's log return of TLT; (f) the term spread,
   (^TYX - ^IRX)/100. Corporate bond market: (g) the default return spread, the
   month's log return of IGLB minus that of TLT.
4. For each portfolio and each predictor separately, fit by ordinary least
   squares with an intercept: excess return in month s+1 = a + b x predictor at
   month-end s, using every month pair in the available window (at least 24
   pairs; with fewer, hold nothing). The individual forecast for month-end s is
   a + b x predictor at s.
5. Form the weighted combination forecast (WC) as the weighted sum of the seven
   individual forecasts, with each weight proportional to 1 divided by that
   regression's residual variance and the weights summing to 1. Compute it for
   every past month-end in the window and for the decision date, using the
   coefficients and weights estimated on the decision date.
6. Let m be the mean excess return of the portfolio over the same month pairs.
   Estimate delta as the sum over pairs of (excess return in s+1 - m) x (WC at
   s - m), divided by the sum of (WC at s - m) squared. Delta is not restricted
   to lie between 0 and 1. The iterated forecast for next month is
   (1 - delta) x m + delta x WC at the decision date.
7. Impose a non-negative risk premium: if the iterated forecast is below zero,
   set it to zero.
8. The portfolio's raw weight is the forecast divided by (5 x variance of its
   monthly excess returns), where the variance uses the last 60 months, or all
   months available if fewer. Clip the raw weight to the range 0 to 5.
9. Each of the five portfolios gets an equal share of capital: its target weight
   is its raw weight divided by 5. If the five target weights sum to more than 2,
   scale them all down proportionally so the sum is 2. The rest stays in cash.
   TLT, ^GSPC, ^IRX and ^TYX always have weight 0.

Implementation notes
* lookback = 700 sessions (about 33 months). The first month in the window has no
  previous month-end, so its row (including its partial sum of squared returns)
  is dropped. Its close still serves as the previous month-end of the next month.
* The decision date's close is the latest month-end. (At the engine's forced
  initial decision, which is not a month-end, the latest close stands in.)
* Missing ^GSPC, ^IRX and ^TYX closes are forward-filled.
* A pair (s, s+1) needs all predictors at s and the ETF return in s+1. The same
  pairs are used for all seven regressions and for m.
* Residual variance is SSR / (n - 2). A predictor with zero variance is left out
  of the combination. If the sum of squared (WC - m) is near zero, delta = 0.
* The variance in rule 8 is the sample variance (ddof=1) of the monthly excess
  returns up to the decision date.
* A portfolio with insufficient data gets weight 0; the divisor stays 5.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PORTFOLIOS = ["LQD", "HYG", "IGSB", "IGIB", "IGLB"]
INDEX_TICKERS = ["^GSPC", "^IRX", "^TYX"]
MIN_PAIRS = 24
RISK_AVERSION = 5.0
VAR_MONTHS = 60
MAX_RAW_WEIGHT = 5.0
MAX_GROSS = 2.0
ZERO_RANGE = 1e-12
ZERO_SUM_SQUARES = 1e-16


def _raw_weight(predictors: np.ndarray, excess: np.ndarray) -> float:
    """Raw weight of one portfolio from month-end predictors and excess returns.

    Row i of ``predictors`` and element i of ``excess`` belong to the same month;
    the last row is the decision month.
    """
    lagged = predictors[:-1]
    ahead = excess[1:]
    valid = np.isfinite(lagged).all(axis=1) & np.isfinite(ahead)
    x_pairs = lagged[valid]
    y = ahead[valid]
    x_last = predictors[-1]
    n = len(y)
    if n < MIN_PAIRS or not np.isfinite(x_last).all():
        return 0.0

    fitted = []
    latest = []
    precision = []
    for k in range(x_pairs.shape[1]):
        x = x_pairs[:, k]
        if np.ptp(x) <= ZERO_RANGE:
            continue
        x_dev = x - x.mean()
        slope = float(np.dot(x_dev, y - y.mean()) / np.dot(x_dev, x_dev))
        intercept = float(y.mean() - slope * x.mean())
        values = intercept + slope * x
        residual_var = float(((y - values) ** 2).sum()) / (n - 2)
        if residual_var <= 0.0:
            continue
        fitted.append(values)
        latest.append(intercept + slope * x_last[k])
        precision.append(1.0 / residual_var)
    if not precision:
        return 0.0

    combo_weights = np.array(precision) / np.sum(precision)
    wc_past = np.column_stack(fitted) @ combo_weights
    wc_last = float(np.dot(latest, combo_weights))

    mean = float(y.mean())
    wc_dev = wc_past - mean
    denom = float(np.dot(wc_dev, wc_dev))
    delta = float(np.dot(y - mean, wc_dev)) / denom if denom > ZERO_SUM_SQUARES else 0.0
    forecast = max((1.0 - delta) * mean + delta * wc_last, 0.0)

    history = excess[np.isfinite(excess)][-VAR_MONTHS:]
    variance = float(np.var(history, ddof=1))
    if not np.isfinite(variance) or variance <= 0.0 or not np.isfinite(forecast):
        return 0.0
    return float(min(max(forecast / (RISK_AVERSION * variance), 0.0), MAX_RAW_WEIGHT))


class Strategy(BaseStrategy):
    universe = ["LQD", "HYG", "IGSB", "IGIB", "IGLB", "TLT", "^GSPC", "^IRX", "^TYX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        closes = prices.copy()
        closes[INDEX_TICKERS] = closes[INDEX_TICKERS].ffill()
        months = closes.index.to_period("M")
        month_end = closes.groupby(months).last()
        if len(month_end) < MIN_PAIRS + 2:
            return {t: 0.0 for t in PORTFOLIOS}

        log_ret = np.log(month_end[PORTFOLIOS + ["TLT", "^GSPC"]]).diff()
        squared = closes["^GSPC"].pct_change() ** 2
        stock_var = squared.groupby(months).sum()
        bill = month_end["^IRX"]
        long_yield = month_end["^TYX"]

        predictors = pd.DataFrame(
            {
                "stock_var": stock_var,
                "stock_ret": log_ret["^GSPC"],
                "bill_yield": bill / 100.0,
                "long_yield": long_yield / 100.0,
                "tlt_ret": log_ret["TLT"],
                "term_spread": (long_yield - bill) / 100.0,
                "default_ret": log_ret["IGLB"] - log_ret["TLT"],
            }
        )
        riskless = bill.shift(1) / 1200.0
        excess = log_ret[PORTFOLIOS].sub(riskless, axis=0)

        x = predictors.iloc[1:].to_numpy(dtype=float)
        targets = {
            t: _raw_weight(x, excess[t].iloc[1:].to_numpy(dtype=float)) / len(PORTFOLIOS)
            for t in PORTFOLIOS
        }

        total = sum(targets.values())
        if total > MAX_GROSS:
            targets = {t: w * MAX_GROSS / total for t, w in targets.items()}
        return {t: float(w) for t, w in targets.items()}

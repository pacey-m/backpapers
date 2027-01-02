"""Signed path dependence on currencies (monthly dynamic moving average).

Paper: Dias, F. S. and Peters, G. W. (2020), "A Non-parametric Test and
Predictive Model for Signed Path Dependence", Computational Economics 56,
461-498. doi:10.1007/s10614-019-09934-7

Rules (meta.json "rules"):
1. Trade nine currencies against the US dollar, each treated separately. Prices
   are taken at the last session of each month. r(t) is the monthly log-return of
   the foreign currency priced in dollars: the log change of the pair for
   AUD_USD, EUR_USD, GBP_USD and NZD_USD, and minus the log change for USD_CAD,
   USD_CHF, USD_JPY, USD_NOK and USD_SEK.
2. The signal uses these monthly spot log-returns only, without interest. The
   portfolio is decided once a month, on the last session of the month, using the
   returns up to and including that month.
3. Estimation uses a rolling window of the latest z = 110 monthly returns (half
   of the paper's sample, made even); the oldest return drops out as a new one
   arrives. A currency with fewer than 110 returns at the tuning date gets zero
   weight.
4. The tuning stage (rules 5 and 6) is redone every 6 months, on the window
   ending at the most recent end of March or end of September up to and
   including the decision date (our choice of anchor). The training stage
   (rule 7) is redone every month on the window ending at the decision date.
5. Tuning, test statistic: let m be the mean of the 110 window returns and
   x(t) = r(t) - m. For t = 6..110 compute w(t) = (1/5) * sum over i = 1..5 of
   sign(x(t-i) + ... + x(t-1)), and d(t) = x(t) * w(t). Let N = 105, dbar the
   mean of the N values of d, and gamma(tau) = (1/N) * sum of
   (d(j) - dbar) * (d(j - |tau|) - dbar) over the available pairs. The statistic
   is H = dbar / sqrt((sum over tau = -5..5 of gamma(tau)) / N).
6. Tuning, decision: the currency is traded only if |H| > 1.96 (two-sided test
   at 5%, our choice). Its dependence sign zeta is +1 if H > 1.96 (continuation)
   and -1 if H < -1.96 (reversal). Keep m as the long-run mean used for
   prediction. Otherwise the currency has zero weight until the next tuning. If
   the variance sum is not positive, do not trade it.
7. Training: split the latest 110-return window into a first half (returns 1-55)
   and a second half (returns 56-110), and let m1 be the mean of the first half.
   For each candidate lookback n = 1..12 (candidate set is our choice), predict
   every return i of the second half as p(i) = zeta * sign(sum over
   k = i-n..i-1 of (r(k) - m1)), and compute G(n) = sum of r(i) * p(i). Keep the
   n with the largest G (smallest n on a tie). zeta is the one from the current
   tuning.
8. Prediction, at each month-end t for each traded currency:
   s = zeta * sign(sum of (r(t-k) - m) for k = 0..n-1), with n from this month's
   training and m and zeta from the latest tuning. s = +1 means buy the foreign
   currency, s = -1 means sell it, and 0 means no position.
9. Portfolio: each of the nine currencies has a fixed slice of 1/9 of NAV. The
   weight on the foreign currency is s/9 (for the USD_xxx pairs the pair weight
   is -s/9). Slices of currencies that are not traded stay empty, so gross
   exposure is at most 1.

Implementation notes
* Month-end closes are each pair's last non-missing daily price in each calendar
  month. Everything is recomputed from the window on every call (no state).
* The engine's forced first decision is not a month-end: there the latest close
  stands in for the current month-end. An unfinished March or September is not
  used as a tuning date.
* lookback = 2600 weekdays (about 119 months) covers the 110 returns ending at a
  tuning date up to 5 months before the decision date.
* sign(0) = 0.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 110
HALF = WINDOW // 2
TEST_HORIZON = 5
HAC_LAGS = 5
CRITICAL_VALUE = 1.96
MAX_N = 12
TUNING_MONTHS = [3, 9]


def _tune(window: np.ndarray) -> tuple[int, float]:
    """Return (zeta, m) for a 110-return window; zeta = 0 means not traded."""
    mean = float(window.mean())
    x = window - mean
    count = WINDOW - TEST_HORIZON
    lagged_sum = np.zeros(count)
    sign_sum = np.zeros(count)
    for i in range(1, TEST_HORIZON + 1):
        lagged_sum += x[TEST_HORIZON - i:WINDOW - i]
        sign_sum += np.sign(lagged_sum)
    d = x[TEST_HORIZON:] * sign_sum / TEST_HORIZON
    d_bar = float(d.mean())
    e = d - d_bar
    variance = float(np.dot(e, e)) / count
    for tau in range(1, HAC_LAGS + 1):
        variance += 2.0 * float(np.dot(e[tau:], e[:-tau])) / count
    if not variance > 0.0:
        return 0, mean
    statistic = d_bar / math.sqrt(variance / count)
    if statistic > CRITICAL_VALUE:
        return 1, mean
    if statistic < -CRITICAL_VALUE:
        return -1, mean
    return 0, mean


def _train(window: np.ndarray, zeta: int) -> int:
    """Return the lookback n with the largest gain on the second half of the window."""
    y = window - window[:HALF].mean()
    best_n = 1
    best_gain = -math.inf
    for n in range(1, MAX_N + 1):
        sums = np.array([y[i - n:i].sum() for i in range(HALF, WINDOW)])
        gain = float(np.dot(window[HALF:], zeta * np.sign(sums)))
        if gain > best_gain:
            best_n, best_gain = n, gain
    return best_n


class Strategy(BaseStrategy):
    universe = [
        "AUD_USD", "EUR_USD", "GBP_USD", "NZD_USD",
        "USD_CAD", "USD_CHF", "USD_JPY", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 2600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        result = {pair: 0.0 for pair in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).last()

        completed = month_end.index if ctx.is_month_end else month_end.index[:-1]
        anchors = completed[completed.month.isin(TUNING_MONTHS)]
        if len(anchors) == 0:
            return result
        tuning_month = anchors[-1]
        slice_weight = 1.0 / len(self.universe)

        for pair in self.universe:
            closes = month_end[pair].dropna()
            direction = -1.0 if pair.startswith("USD_") else 1.0
            returns = direction * np.diff(np.log(closes.to_numpy(dtype=float)))

            tuning_end = int((closes.index <= tuning_month).sum()) - 1  # returns up to the tuning date
            if tuning_end < WINDOW:
                continue
            zeta, mean = _tune(returns[tuning_end - WINDOW:tuning_end])
            if zeta == 0:
                continue

            n = _train(returns[-WINDOW:], zeta)
            signal = zeta * float(np.sign((returns[-n:] - mean).sum()))
            result[pair] = float(direction * signal * slice_weight)

        return result

"""Momentum hedged with volatility-regime CAPM betas.

Paper: Abdymomunov, A. and Morley, J. (2011), "Time variation of CAPM betas
across market volatility regimes", Applied Financial Economics.
doi:10.1080/09603107.2011.577010

Rules (meta.json "rules"):
1. Rebalance at the close of the last session of each month. Candidates are the
   S&P 500 members on that date.
2. Momentum signal: each stock's total return from the month-end close 12 months
   earlier to the month-end close 1 month earlier (11 months of return, skipping
   the latest month). Only stocks with both prices and a price on the decision
   date are ranked.
3. Winners are the top 10% of ranked stocks and losers the bottom 10% (number in
   each leg = floor of 10% of the ranked count). Each leg is equally weighted:
   winners total +0.70 of NAV, losers total -0.70 of NAV.
4. Market returns are SPY's daily simple returns over all sessions available in
   the history window (at most the latest 699 returns). If fewer than 252 returns
   are available, or fewer than 50 stocks can be ranked, hold nothing.
5. Fit a two-state Markov-switching model to the SPY returns: in state s the
   return is normal with mean mu_s and variance var_s, and states follow a
   first-order Markov chain. Estimate by maximum likelihood with the EM
   algorithm (Hamilton filter and Kim smoother). The state with the larger
   variance is the high-volatility regime and the other is the low-volatility
   regime.
6. Spread return series: for each day in the same window, the equal-weighted
   average daily return of the current winners (stocks with a return that day)
   minus that of the current losers.
7. For each regime s, estimate the spread's beta by weighted least squares of the
   spread return on the SPY return with an intercept, using the smoothed
   probability of regime s on each day as the weight. If a regime's weights sum
   to less than 40 days, use the ordinary full-window beta for that regime.
8. Forecast regime probabilities for the next 21 sessions by applying the
   transition matrix 1 to 21 times to the filtered probabilities on the decision
   date, and average the 21 results. The forecast beta is the low-regime beta
   times the average low-regime probability plus the high-regime beta times the
   average high-regime probability.
9. Hold an SPY weight of -0.70 times the forecast beta, limited to the range
   -0.60 to +0.60. Total gross exposure is therefore at most 2. Unused capital
   stays in cash and earns nothing.

Implementation notes
* History window: the engine's index price history starts in 2016, so lookback
  can be at most about 500 sessions. The window therefore holds at most 499
  returns, inside the 699-return cap of rule 4.
* SPY is only the market series and hedge; it is excluded from the ranking.
* Month-end closes are the close on the last session of each calendar month in
  the window, the decision date counting as the current one. No price is
  forward-filled. Ties in the momentum ranking are broken by ticker.
* EM start: both means = sample mean; variances 0.5 and 3 times the sample
  variance; stay probability 0.98; initial state probabilities 0.5/0.5. At most
  200 iterations, stopping when the log-likelihood improves by less than 1e-6.
  Variances are floored at 0.05 times the sample variance and stay
  probabilities clipped to [0.5, 0.999]. The forward-backward recursion is
  scaled to avoid underflow.
* Days without a spread return are dropped from the regressions, and the
  40-day threshold applies to the weights of the remaining days.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE_TICKER = "SPY"
FORMATION_MONTHS = 12
SKIP_MONTHS = 1
LEG_FRACTION_DIVISOR = 10  # 10% of the ranked stocks in each leg
LEG_WEIGHT = 0.70
MAX_RETURNS = 699
MIN_RETURNS = 252
MIN_RANKED = 50
MIN_REGIME_DAYS = 40.0
FORECAST_SESSIONS = 21
MAX_HEDGE = 0.60

EM_MAX_ITER = 200
EM_TOL = 1e-6
INIT_VAR_MULTIPLES = (0.5, 3.0)
INIT_STAY = 0.98
VAR_FLOOR_MULTIPLE = 0.05
MIN_STAY = 0.5
MAX_STAY = 0.999
TINY = 1e-12


def forward_backward(
    y: np.ndarray, mu: np.ndarray, var: np.ndarray, trans: np.ndarray, init: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """Scaled Hamilton filter and Kim smoother for the two-state model.

    Returns filtered probabilities, smoothed probabilities, the expected
    transition counts and the log-likelihood.
    """
    n = len(y)
    log_dens = -0.5 * (np.log(2.0 * math.pi * var) + (y[:, None] - mu) ** 2 / var)
    shift = log_dens.max(axis=1)
    dens = np.exp(log_dens - shift[:, None])
    b0 = dens[:, 0].tolist()
    b1 = dens[:, 1].tolist()
    p00, p01 = float(trans[0, 0]), float(trans[0, 1])
    p10, p11 = float(trans[1, 0]), float(trans[1, 1])

    filtered = [(0.0, 0.0)] * n
    scale = [0.0] * n
    pred0, pred1 = float(init[0]), float(init[1])
    for t in range(n):
        a0 = pred0 * b0[t]
        a1 = pred1 * b1[t]
        total = a0 + a1
        a0 /= total
        a1 /= total
        filtered[t] = (a0, a1)
        scale[t] = total
        pred0 = a0 * p00 + a1 * p10
        pred1 = a0 * p01 + a1 * p11

    backward = [(1.0, 1.0)] * n
    x00 = x01 = x10 = x11 = 0.0
    beta0 = beta1 = 1.0
    for t in range(n - 2, -1, -1):
        u0 = b0[t + 1] * beta0 / scale[t + 1]
        u1 = b1[t + 1] * beta1 / scale[t + 1]
        a0, a1 = filtered[t]
        x00 += a0 * p00 * u0
        x01 += a0 * p01 * u1
        x10 += a1 * p10 * u0
        x11 += a1 * p11 * u1
        beta0 = p00 * u0 + p01 * u1
        beta1 = p10 * u0 + p11 * u1
        backward[t] = (beta0, beta1)

    alpha = np.array(filtered)
    smoothed = alpha * np.array(backward)
    smoothed = smoothed / smoothed.sum(axis=1, keepdims=True)
    counts = np.array([[x00, x01], [x10, x11]])
    loglik = float(np.log(np.array(scale)).sum() + shift.sum())
    return alpha, smoothed, counts, loglik


def fit_markov_switching(
    y: np.ndarray, sample_var: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """EM estimate. Returns (variances, transition matrix, filtered, smoothed)."""
    mu = np.array([y.mean(), y.mean()])
    var = np.array([m * sample_var for m in INIT_VAR_MULTIPLES])
    trans = np.array([[INIT_STAY, 1.0 - INIT_STAY], [1.0 - INIT_STAY, INIT_STAY]])
    init = np.array([0.5, 0.5])
    var_floor = VAR_FLOOR_MULTIPLE * sample_var

    previous = -math.inf
    iteration = 0
    while True:
        filtered, smoothed, counts, loglik = forward_backward(y, mu, var, trans, init)
        if loglik - previous < EM_TOL or iteration >= EM_MAX_ITER:
            return var, trans, filtered, smoothed
        previous = loglik
        iteration += 1

        weight = np.maximum(smoothed.sum(axis=0), TINY)
        mu = (smoothed * y[:, None]).sum(axis=0) / weight
        var = (smoothed * (y[:, None] - mu) ** 2).sum(axis=0) / weight
        var = np.maximum(var, var_floor)
        row_totals = np.maximum(counts.sum(axis=1), TINY)
        stay0 = float(np.clip(counts[0, 0] / row_totals[0], MIN_STAY, MAX_STAY))
        stay1 = float(np.clip(counts[1, 1] / row_totals[1], MIN_STAY, MAX_STAY))
        trans = np.array([[stay0, 1.0 - stay0], [1.0 - stay1, stay1]])
        init = np.maximum(smoothed[0], TINY)
        init = init / init.sum()


def weighted_beta(x: np.ndarray, y: np.ndarray, w: np.ndarray) -> float:
    """Slope of a weighted least-squares regression of y on x with an intercept."""
    total = float(w.sum())
    if total <= 0.0:
        return 0.0
    x_dev = x - float((w * x).sum()) / total
    y_dev = y - float((w * y).sum()) / total
    denom = float((w * x_dev ** 2).sum())
    if denom <= 0.0:
        return 0.0
    return float((w * x_dev * y_dev).sum()) / denom


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if HEDGE_TICKER not in prices.columns:
            return {}
        spy = prices[HEDGE_TICKER]
        market = (spy / spy.shift(1) - 1.0).dropna().iloc[-MAX_RETURNS:]
        if len(market) < MIN_RETURNS:
            return {}

        # Momentum ranking on month-end closes.
        stocks = prices.drop(columns=HEDGE_TICKER)
        is_month_last = ~prices.index.to_period("M").duplicated(keep="last")
        month_end = stocks.loc[is_month_last]
        if len(month_end) < FORMATION_MONTHS + 1:
            return {}
        start = month_end.iloc[-(FORMATION_MONTHS + 1)]
        end = month_end.iloc[-(SKIP_MONTHS + 1)]
        signal = end / start - 1.0
        signal = signal[stocks.iloc[-1].notna()]
        signal = signal.replace([np.inf, -np.inf], np.nan).dropna()
        if len(signal) < MIN_RANKED:
            return {}
        ranked = signal.sort_index().sort_values(ascending=False, kind="stable")
        leg_size = len(ranked) // LEG_FRACTION_DIVISOR
        winners = list(ranked.index[:leg_size])
        losers = list(ranked.index[-leg_size:])

        # Two-state volatility regime model of the market.
        y = market.to_numpy(dtype=float)
        sample_var = float(np.var(y, ddof=1))
        if not sample_var > 0.0:
            return {}
        var, trans, filtered, smoothed = fit_markov_switching(y, sample_var)
        high = int(np.argmax(var))
        low = 1 - high

        # Winners-minus-losers daily returns over the same window.
        legs = stocks[winners + losers]
        returns = legs / legs.shift(1) - 1.0
        spread = returns[winners].mean(axis=1) - returns[losers].mean(axis=1)
        spread_values = spread.reindex(market.index).to_numpy(dtype=float)
        valid = np.isfinite(spread_values)
        x = y[valid]
        z = spread_values[valid]

        full_beta = weighted_beta(x, z, np.ones(len(x)))
        betas = [full_beta, full_beta]
        for state in (0, 1):
            w = smoothed[valid, state]
            if float(w.sum()) >= MIN_REGIME_DAYS:
                betas[state] = weighted_beta(x, z, w)

        # Average regime probabilities over the next 21 sessions.
        prob = filtered[-1]
        prob_sum = np.zeros(2)
        for _ in range(FORECAST_SESSIONS):
            prob = prob @ trans
            prob_sum = prob_sum + prob
        average = prob_sum / FORECAST_SESSIONS

        forecast_beta = betas[low] * float(average[low]) + betas[high] * float(average[high])
        hedge = float(np.clip(-LEG_WEIGHT * forecast_beta, -MAX_HEDGE, MAX_HEDGE))

        target = {ticker: LEG_WEIGHT / leg_size for ticker in winners}
        target.update({ticker: -LEG_WEIGHT / leg_size for ticker in losers})
        target[HEDGE_TICKER] = hedge
        return target

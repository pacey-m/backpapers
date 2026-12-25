"""Futures momentum hedged with volatility-regime equity betas.

Paper: Abdymomunov, A. and Morley, J. (2011), "Time variation of CAPM betas
across market volatility regimes", Applied Financial Economics.
doi:10.1080/09603107.2011.577010

Rules (meta.json "rules"):
1. Momentum universe: ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F,
   LE=F, 6E=F, 6J=F, 6A=F. ES=F is the market proxy and hedge and is never
   ranked.
2. Rebalance at the last session of each month t, using data up to and
   including that close.
3. Signal for each momentum market: the close at month-end t-1 divided by the
   close at month-end t-12, minus 1 (12-1 month momentum, skipping the latest
   month). A market is eligible only if both closes exist.
4. Rank eligible markets by the signal and set k = floor(number eligible / 3)
   (4 when all 13 are eligible). Go long the top k with weight +0.75/k each and
   short the bottom k with weight -0.75/k each. All other momentum markets get
   zero. If fewer than 6 markets are eligible, hold nothing.
5. Estimation sample: the last up to 650 daily simple returns ending on the
   decision date (at least 252 are required, otherwise hold nothing). The market
   return m is the daily return of ES=F. The spread return y is the sum over the
   selected markets of today's momentum weight times that market's daily return
   (today's holdings applied to past returns, with a missing return counted as
   zero). Days with a missing ES=F return are dropped.
6. Fit a two-state first-order Markov-switching model jointly to (m, y). In
   state s, m is normal with mean mu_s and variance v_s, and y is normal with
   mean a_s + b_s * m and residual variance w_s. Both series share the same
   state, and the states have a 2x2 transition matrix.
7. Estimate by maximum likelihood with the EM algorithm (Hamilton filter and Kim
   smoother). Initialise by assigning a day to the high-volatility state when
   the trailing 21-day standard deviation of m is above its median over the
   sample, with both probabilities of staying in a state equal to 0.95. Stop
   after 200 iterations or when the log-likelihood improves by less than 1e-6.
   The high-volatility state H is the one with the larger v_s, the other is L.
8. Take the filtered probability q of state H on the decision date. Forecast it
   for each of the next 21 sessions with the estimated transition matrix
   (q_h = pi + lambda^h * (q - pi), where pi is the stationary probability of H,
   lambda = p_HH + p_LL - 1 and h = 1..21), and let p be the average of the 21
   forecasts.
9. Expected spread beta = p * b_H + (1 - p) * b_L.
10. If the EM fit produces non-finite values, or either state's total smoothed
    probability is below 20 observations, use instead the ordinary least-squares
    beta of y on m over the same sample.
11. Hedge: the ES=F weight is minus the expected beta, limited to the range -0.5
    to +0.5. Gross exposure is therefore at most 2.0.
12. Hold the target weights until the next month-end. Unused capital stays in
    cash.

Implementation notes
* Month-end closes are the last available close of each calendar month in the
  window; the decision date's month is month t. (On the engine's forced initial
  decision, which need not be a month-end, its month still counts as t.)
* Ties in the ranking are broken by the order of the instrument list (stable
  sort), both at the top and at the bottom.
* Prices are forward-filled by at most 5 sessions before daily returns are
  computed. lookback = 656 rows: 650 returns need 651 prices, plus 5 for the fill.
* m and y are multiplied by 100 inside the EM (betas are unchanged). v_s and w_s
  are floored at 1e-4 times the full-sample variance of m and y.
* The 21-day standard deviation median uses only days where it is defined; the
  first 20 days start in the low state. Initial parameters are the M-step on
  these hard assignments, including the initial state probability (that of the
  first day).
* A degenerate fit (empty state, zero variance) counts as non-finite (rule 10).
* Futures contracts are large, so a small account cannot hold these weights.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "ES=F"
MOMENTUM = [
    "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F", "ZC=F",
    "ZS=F", "ZW=F", "LE=F", "6E=F", "6J=F", "6A=F",
]
MIN_ELIGIBLE = 6
LEG = 0.75
FFILL_LIMIT = 5
MAX_RETURNS = 650
MIN_RETURNS = 252
VOL_WINDOW = 21
STAY_PROB = 0.95
MAX_ITER = 200
TOL = 1e-6
SCALE = 100.0
VAR_FLOOR = 1e-4
MIN_STATE_OBS = 20.0
HORIZON = 21
MAX_HEDGE = 0.5


def _emissions(
    m: np.ndarray, y: np.ndarray, gamma: np.ndarray, floor_m: float, floor_y: float
) -> tuple[np.ndarray, ...] | None:
    """Gamma-weighted (mu, v, a, b, w) per state, or None if degenerate."""
    total = gamma.sum(axis=0)
    if not np.all(total > 0.0):
        return None
    mu = (gamma * m[:, None]).sum(axis=0) / total
    dm = m[:, None] - mu
    var_m = (gamma * dm ** 2).sum(axis=0) / total
    if not np.all(var_m > 0.0):
        return None
    mean_y = (gamma * y[:, None]).sum(axis=0) / total
    b = (gamma * dm * (y[:, None] - mean_y)).sum(axis=0) / total / var_m
    a = mean_y - b * mu
    resid = y[:, None] - a - b * m[:, None]
    w = np.maximum((gamma * resid ** 2).sum(axis=0) / total, floor_y)
    v = np.maximum(var_m, floor_m)
    params = (mu, v, a, b, w)
    if not all(np.all(np.isfinite(x)) for x in params) or not np.all(w > 0.0):
        return None
    return params


def _e_step(
    m: np.ndarray,
    y: np.ndarray,
    params: tuple[np.ndarray, ...],
    trans: np.ndarray,
    init: np.ndarray,
) -> tuple[float, tuple[float, float], np.ndarray, np.ndarray] | None:
    """Hamilton filter and Kim smoother.

    Returns (log-likelihood, last filtered probabilities, smoothed
    probabilities, summed pairwise smoothed probabilities).
    """
    mu, v, a, b, w = params
    resid_m = m[:, None] - mu
    resid_y = y[:, None] - a - b * m[:, None]
    log_dens = (
        -0.5 * (np.log(2.0 * math.pi * v) + resid_m ** 2 / v)
        - 0.5 * (np.log(2.0 * math.pi * w) + resid_y ** 2 / w)
    ).tolist()
    p00, p01, p10, p11 = trans.ravel().tolist()

    pred0, pred1 = init.tolist()
    predicted: list[tuple[float, float]] = []
    filtered: list[tuple[float, float]] = []
    loglik = 0.0
    for l0, l1 in log_dens:
        j0 = l0 + math.log(pred0) if pred0 > 0.0 else -math.inf
        j1 = l1 + math.log(pred1) if pred1 > 0.0 else -math.inf
        top = max(j0, j1)
        if not math.isfinite(top):
            return None
        e0 = math.exp(j0 - top)
        e1 = math.exp(j1 - top)
        norm = e0 + e1
        loglik += top + math.log(norm)
        f0, f1 = e0 / norm, e1 / norm
        predicted.append((pred0, pred1))
        filtered.append((f0, f1))
        pred0 = f0 * p00 + f1 * p10
        pred1 = f0 * p01 + f1 * p11

    n = len(filtered)
    smoothed = [filtered[-1]] * n
    s0, s1 = filtered[-1]
    x00 = x01 = x10 = x11 = 0.0
    for t in range(n - 2, -1, -1):
        next0, next1 = predicted[t + 1]
        r0 = s0 / next0 if next0 > 0.0 else 0.0
        r1 = s1 / next1 if next1 > 0.0 else 0.0
        f0, f1 = filtered[t]
        j00, j01 = f0 * p00 * r0, f0 * p01 * r1
        j10, j11 = f1 * p10 * r0, f1 * p11 * r1
        x00 += j00
        x01 += j01
        x10 += j10
        x11 += j11
        s0, s1 = j00 + j01, j10 + j11
        smoothed[t] = (s0, s1)

    if not math.isfinite(loglik):
        return None
    return loglik, filtered[-1], np.array(smoothed), np.array([[x00, x01], [x10, x11]])


def _regime_beta(market: np.ndarray, spread: np.ndarray) -> float | None:
    """Expected spread beta from the two-state model, or None to use OLS."""
    m = market * SCALE
    y = spread * SCALE
    floor_m = VAR_FLOOR * float(np.var(m))
    floor_y = VAR_FLOOR * float(np.var(y))

    # Initial hard split on trailing volatility (undefined days start low).
    vol = pd.Series(m).rolling(VOL_WINDOW).std().to_numpy()
    median = float(np.median(vol[VOL_WINDOW - 1:]))
    high = vol > median
    gamma = np.column_stack([~high, high]).astype(float)

    params = _emissions(m, y, gamma, floor_m, floor_y)
    if params is None:
        return None
    trans = np.array([[STAY_PROB, 1.0 - STAY_PROB], [1.0 - STAY_PROB, STAY_PROB]])
    result = _e_step(m, y, params, trans, gamma[0])
    if result is None:
        return None

    for _ in range(MAX_ITER):
        loglik, _, smoothed, pairs = result
        params = _emissions(m, y, smoothed, floor_m, floor_y)
        row_totals = pairs.sum(axis=1)
        if params is None or not np.all(row_totals > 0.0):
            return None
        trans = pairs / row_totals[:, None]
        result = _e_step(m, y, params, trans, smoothed[0])
        if result is None:
            return None
        if result[0] - loglik < TOL:
            break

    _, last_filtered, smoothed, _ = result
    if not np.all(smoothed.sum(axis=0) >= MIN_STATE_OBS):
        return None

    v, b = params[1], params[3]
    h = 1 if v[1] > v[0] else 0
    low = 1 - h
    q = last_filtered[h]
    p_hh = float(trans[h, h])
    p_ll = float(trans[low, low])
    lam = p_hh + p_ll - 1.0
    denom = 2.0 - p_hh - p_ll
    if denom > 0.0:
        stationary = (1.0 - p_ll) / denom
        forecasts = [stationary + lam ** step * (q - stationary) for step in range(1, HORIZON + 1)]
        p = sum(forecasts) / HORIZON
    else:
        p = q  # both states absorbing: the probability never changes
    beta = float(p * b[h] + (1.0 - p) * b[low])
    return beta if math.isfinite(beta) else None


def _ols_beta(market: np.ndarray, spread: np.ndarray) -> float:
    dm = market - market.mean()
    sxx = float(np.dot(dm, dm))
    if sxx <= 0.0:
        return 0.0
    return float(np.dot(dm, spread - spread.mean())) / sxx


class Strategy(BaseStrategy):
    universe = [
        "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F", "ZC=F",
        "ZS=F", "ZW=F", "LE=F", "6E=F", "6J=F", "6A=F", "ES=F",
    ]
    rebalance = "M"
    lookback = 656

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in self.universe}

        # 12-1 month momentum from month-end closes.
        month_end = prices[MOMENTUM].groupby(prices.index.to_period("M")).last()
        if len(month_end) < 13:
            return flat
        recent = month_end.iloc[-2]
        base = month_end.iloc[-13]
        signal: dict[str, float] = {}
        for ticker in MOMENTUM:
            end, start = float(recent[ticker]), float(base[ticker])
            if math.isfinite(end) and math.isfinite(start) and start != 0.0:
                signal[ticker] = end / start - 1.0
        if len(signal) < MIN_ELIGIBLE:
            return flat

        ranked = sorted(signal, key=lambda ticker: signal[ticker], reverse=True)
        k = len(ranked) // 3
        momentum = {ticker: LEG / k for ticker in ranked[:k]}
        momentum.update({ticker: -LEG / k for ticker in ranked[-k:]})

        # Estimation sample of daily market and spread returns.
        filled = prices.ffill(limit=FFILL_LIMIT)
        returns = (filled / filled.shift(1) - 1.0).replace([np.inf, -np.inf], np.nan)
        returns = returns.iloc[1:].iloc[-MAX_RETURNS:]
        returns = returns[returns[MARKET].notna()]
        if len(returns) < MIN_RETURNS:
            return flat
        selected = list(momentum)
        market = returns[MARKET].to_numpy(dtype=float)
        spread = returns[selected].fillna(0.0).to_numpy(dtype=float) @ np.array(
            [momentum[ticker] for ticker in selected]
        )

        beta = _regime_beta(market, spread)
        if beta is None:
            beta = _ols_beta(market, spread)

        target = dict(flat)
        target.update(momentum)
        target[MARKET] = float(min(max(-beta, -MAX_HEDGE), MAX_HEDGE))
        return target

"""Price-factor stock selection with a breadth regime filter and trailing stop.

Paper: An Xiangjing (安向京), Jiao, Z. and Chen, A. (2026), "StockASkill: A
Local-First AgentSkill for Intelligent Stock Selection", arXiv:2611.09528.
doi:10.48550/arxiv.2611.09528

Rules (meta.json "rules"):
1. The function runs every session. A selection day is the first session of each
   calendar month (the latest date is in a different month from the previous
   session). Orders execute at the next session's close.
2. On a selection day, the eligible stocks are that day's S&P 500 members with a
   complete run of the last 251 daily closes.
3. Momentum input: close 21 sessions ago divided by close 126 sessions ago,
   minus 1. Reversal input: latest close divided by close 21 sessions ago, minus
   1. Volatility input: sample standard deviation of the last 250 daily simple
   returns times the square root of 250.
4. For each of the three inputs, across eligible stocks: clip values to the
   median plus or minus 3 times the median absolute deviation (unscaled), then
   convert to z-scores using the mean and sample standard deviation of the
   clipped values.
5. Momentum score = 0.7 x Phi(z of momentum) + 0.3 x T, where Phi is the
   standard normal CDF and T is 1 if the 5-session average close is above the
   20-session average and the 20-session average is above the 60-session
   average, else 0. Reversal score = Phi(minus z of reversal input).
   Low-volatility score = Phi(minus z of volatility).
6. Composite score = the simple average of the three scores. Select the 10
   stocks with the highest composite (ties broken by ticker alphabetically).
7. Optimiser inputs for the 10 stocks, from the last 126 daily returns:
   expected returns are the mean daily return times 252; the covariance matrix
   is the Ledoit-Wolf estimate shrunk towards a scaled identity matrix,
   annualised by 252.
8. Choose weights that maximise (expected portfolio return - 2.5%) / portfolio
   volatility, with weights summing to 1 and each between 0 and 0.20. If none of
   the 10 stocks has an expected return above 2.5%, use the minimum-variance
   weights under the same constraints instead.
9. Drawdown limit: compute the maximum drawdown of the portfolio over the same
   126 daily returns, holding the weights constant each day. If it exceeds 12%,
   scale all weights down by the largest factor between 0 and 1 that brings it
   to 12% or less.
10. Breadth: among that day's members with at least 60 closes, take the fraction
    above their 20-session average and the fraction above their 60-session
    average, and average the two. The exposure multiplier is 1.00 if breadth is
    above 65%, 0.25 if below 35%, and 0.60 otherwise.
11. Target weights = optimiser weights x drawdown scaling x exposure multiplier.
    All stocks not selected get zero and the rest of the capital is cash. Breadth
    and weights are updated only on selection days.
12. Trailing stop, checked at every non-selection close: if a held stock's close
    is at or below 92% of its highest close since its entry date, set its weight
    to zero. Other holdings keep their weights. The proceeds stay in cash until
    the next selection day, when the stock may be selected again.
13. On non-selection days with no stop triggered, return no change.

Implementation notes
* The stop is close-based: it is checked on daily closes and fills at the next
  session's close. The peak runs from ctx.entry_date; for a position older than
  the price window (lookback = 480 sessions) it covers the window only.
* Before the first selection day the portfolio is in cash. With fewer than 10
  eligible stocks on a selection day it also holds cash.
* "At least 60 closes" (rule 10) is read as a complete run of the last 60.
* A z-score is 0 when the standard deviation of the clipped values is 0.
* The optimiser is projected gradient ascent with backtracking, started at equal
  weights. If some stock beats 2.5% but no feasible portfolio does, the ratio is
  negative and the result is a local maximum of it, as rule 8 is applied as
  written.
* Ledoit-Wolf uses the 2004 scaled-identity shrinkage intensity.
* Optimiser weights below 1e-8 are numerical noise and are set to zero.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 251
SKIP = 21
MOM_START = 126
VOL_ANNUAL = 250
MAD_CLIP = 3.0
TREND_WEIGHT = 0.3
N_STOCKS = 10
OPT_RETURNS = 126
ANNUAL = 252
RISK_FREE = 0.025
MAX_STOCK = 0.20
MAX_ITER = 500
TOLERANCE = 1e-10
BISECTIONS = 60
MAX_DRAWDOWN = 0.12
BREADTH_SHORT = 20
BREADTH_LONG = 60
BREADTH_HIGH = 0.65
BREADTH_LOW = 0.35
EXPOSURE_HIGH = 1.00
EXPOSURE_MID = 0.60
EXPOSURE_LOW = 0.25
STOP_LEVEL = 0.92
MIN_WEIGHT = 1e-8


def robust_z(x: np.ndarray) -> np.ndarray:
    median = np.median(x)
    mad = np.median(np.abs(x - median))
    clipped = np.clip(x, median - MAD_CLIP * mad, median + MAD_CLIP * mad)
    std = clipped.std(ddof=1)
    if not std > 0.0:
        return np.zeros_like(clipped)
    return (clipped - clipped.mean()) / std


def normal_cdf(z: np.ndarray) -> np.ndarray:
    return np.array([0.5 * (1.0 + math.erf(float(v) / math.sqrt(2.0))) for v in z])


def ledoit_wolf(returns: np.ndarray) -> np.ndarray:
    """Daily covariance shrunk towards a scaled identity (Ledoit and Wolf, 2004)."""
    n_obs, n_assets = returns.shape
    x = returns - returns.mean(axis=0)
    sample = x.T @ x / n_obs
    target = np.eye(n_assets) * (np.trace(sample) / n_assets)
    d2 = float(((sample - target) ** 2).sum())
    b2 = float(((x ** 2).sum(axis=1) ** 2).sum() / n_obs - (sample ** 2).sum()) / n_obs
    shrink = min(max(b2 / d2, 0.0), 1.0) if d2 > 0.0 else 0.0
    return (1.0 - shrink) * sample + shrink * target


def project(v: np.ndarray) -> np.ndarray:
    """Projection onto {sum w = 1, 0 <= w <= MAX_STOCK} by bisection on the shift."""
    low = float(v.min()) - MAX_STOCK
    high = float(v.max())
    for _ in range(BISECTIONS):
        mid = 0.5 * (low + high)
        if np.clip(v - mid, 0.0, MAX_STOCK).sum() > 1.0:
            low = mid
        else:
            high = mid
    return np.clip(v - 0.5 * (low + high), 0.0, MAX_STOCK)


def optimise(mu: np.ndarray, cov: np.ndarray) -> np.ndarray:
    """Maximum-Sharpe weights, or minimum variance if no stock beats the risk-free rate."""
    max_sharpe = bool((mu > RISK_FREE).any())

    def objective(w: np.ndarray) -> float:
        variance = float(w @ cov @ w)
        if not max_sharpe:
            return -variance
        return (float(mu @ w) - RISK_FREE) / math.sqrt(max(variance, 1e-16))

    def gradient(w: np.ndarray) -> np.ndarray:
        cov_w = cov @ w
        if not max_sharpe:
            return -2.0 * cov_w
        vol = math.sqrt(max(float(w @ cov_w), 1e-16))
        return mu / vol - (float(mu @ w) - RISK_FREE) * cov_w / vol ** 3

    w = np.full(len(mu), 1.0 / len(mu))
    value = objective(w)
    step = 1.0
    for _ in range(MAX_ITER):
        grad = gradient(w)
        improved = False
        while step > 1e-12:
            candidate = project(w + step * grad)
            new_value = objective(candidate)
            if new_value >= value + 1e-4 * float(grad @ (candidate - w)):
                improved = True
                break
            step *= 0.5
        if not improved:
            break
        change = float(np.abs(candidate - w).max())
        w, value = candidate, new_value
        if change < TOLERANCE:
            break
        step *= 2.0
    return w


def max_drawdown(daily: np.ndarray) -> float:
    path = np.concatenate(([1.0], np.cumprod(1.0 + daily)))
    return float((1.0 - path / np.maximum.accumulate(path)).max())


def drawdown_scale(daily: np.ndarray) -> float:
    """Largest s in [0, 1] whose scaled portfolio stays within the drawdown limit."""
    if max_drawdown(daily) <= MAX_DRAWDOWN:
        return 1.0
    low, high = 0.0, 1.0
    for _ in range(BISECTIONS):
        mid = 0.5 * (low + high)
        if max_drawdown(mid * daily) <= MAX_DRAWDOWN:
            low = mid
        else:
            high = mid
    return low


def exposure(prices: pd.DataFrame) -> float:
    recent = prices.iloc[-BREADTH_LONG:]
    complete = recent.loc[:, recent.notna().all()]
    latest = complete.iloc[-1]
    above_short = float((latest > complete.iloc[-BREADTH_SHORT:].mean()).mean())
    above_long = float((latest > complete.mean()).mean())
    breadth = 0.5 * (above_short + above_long)
    if breadth > BREADTH_HIGH:
        return EXPOSURE_HIGH
    if breadth < BREADTH_LOW:
        return EXPOSURE_LOW
    return EXPOSURE_MID


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 480

    def weights(
        self, prices: pd.DataFrame, ctx: Context
    ) -> dict[str, float | None] | None:
        if len(prices) >= 2 and prices.index[-1].month != prices.index[-2].month:
            return self._select(prices)
        return self._trailing_stop(prices, ctx)

    def _trailing_stop(
        self, prices: pd.DataFrame, ctx: Context
    ) -> dict[str, float | None] | None:
        held = [t for t in ctx.holdings if t in prices.columns]
        stopped = set()
        for ticker in held:
            since_entry = prices[ticker].loc[ctx.entry_date[ticker]:]
            if since_entry.empty:
                continue
            if float(since_entry.iloc[-1]) <= STOP_LEVEL * float(since_entry.max()):
                stopped.add(ticker)
        if not stopped:
            return None
        return {t: (0.0 if t in stopped else None) for t in held}

    def _select(self, prices: pd.DataFrame) -> dict[str, float]:
        if len(prices) < HISTORY:
            return {}
        window = prices.iloc[-HISTORY:]
        names = sorted(window.columns[window.notna().all()])
        if len(names) < N_STOCKS:
            return {}
        closes = window[names].to_numpy(dtype=float)
        returns = closes[1:] / closes[:-1] - 1.0

        momentum = closes[-1 - SKIP] / closes[-1 - MOM_START] - 1.0
        reversal = closes[-1] / closes[-1 - SKIP] - 1.0
        volatility = returns.std(axis=0, ddof=1) * math.sqrt(VOL_ANNUAL)

        sma5 = closes[-5:].mean(axis=0)
        sma20 = closes[-20:].mean(axis=0)
        sma60 = closes[-60:].mean(axis=0)
        trend = ((sma5 > sma20) & (sma20 > sma60)).astype(float)

        momentum_score = (
            (1.0 - TREND_WEIGHT) * normal_cdf(robust_z(momentum)) + TREND_WEIGHT * trend
        )
        reversal_score = normal_cdf(-robust_z(reversal))
        low_vol_score = normal_cdf(-robust_z(volatility))
        composite = (momentum_score + reversal_score + low_vol_score) / 3.0

        # names are alphabetical, so a stable sort breaks ties by ticker
        chosen = np.argsort(-composite, kind="stable")[:N_STOCKS]
        sample = returns[-OPT_RETURNS:][:, chosen]
        mu = sample.mean(axis=0) * ANNUAL
        cov = ledoit_wolf(sample) * ANNUAL

        optimal = optimise(mu, cov)
        scale = drawdown_scale(sample @ optimal) * exposure(prices)
        return {
            names[i]: (float(w * scale) if w > MIN_WEIGHT else 0.0)
            for i, w in zip(chosen, optimal)
        }

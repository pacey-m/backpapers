"""One-month momentum in a risk-capped ETF portfolio.

Paper: Edén Wallberg, O. and Karolin, A. (2026), "Simple Portfolios that Deliver
Consistent Decent Returns", arXiv:2610.36491.

Rules (meta.json "rules"):
1. Decide on the last session of each month, using adjusted daily closes up to
   and including that day. The portfolio is long-only and unleveraged; whatever
   is not invested stays in cash.
2. A fund is eligible once it has at least 126 daily returns of history.
   Ineligible funds get weight 0.
3. Signal (alpha) for each eligible fund: the natural log of today's close
   divided by the close 21 sessions earlier.
4. Risk model, volatilities: use simple daily returns over the last 500 sessions
   (or all available, if fewer), assuming zero mean. Each fund's daily
   volatility is the square root of the exponentially weighted mean of its
   squared returns, with a half-life of 42 sessions.
5. Risk model, correlations: divide each fund's returns by its current
   volatility and clip the results to the range -4 to +4. Form the exponentially
   weighted second-moment matrix (half-life 126 sessions, weights normalised to
   sum to one) and rescale it to have a unit diagonal, giving the correlation
   matrix C.
6. Risk model, factors: fit C as F F' + D, with F holding 10 factors and D
   diagonal, by maximum-likelihood EM factor analysis. Start from the 10 largest
   eigenpairs of C (F = eigenvectors times square roots of eigenvalues, D =
   diagonal of C minus F F'). Stop when the relative changes in F and D are both
   below 1e-6, or after 500 iterations.
7. The daily covariance matrix is (F F' + D) scaled on both sides by the fund
   volatilities. Annualise it by multiplying by 252.
8. Previous weights (w_pre) are the holdings just before the trade, that is,
   last month's weights after price drift, with cash as the remainder. At the
   first decision they are all zero.
9. Choose new weights w that maximise the sum of alpha times w, minus 0.0005
   times the sum of absolute weight changes from w_pre.
10. Constraints: every weight is between 0 and 10%; the weights sum to at most
    100%; no fund's weight changes by more than 5 percentage points in one
    month; the sum of absolute weight changes is at most 20% (one-way turnover
    of 10%); and the expected annualised volatility from the risk model is at
    most 8%.
11. If drift has pushed a holding above 10%, sell it toward 10% as far as the
    trading limits allow and do not add to it. If no trade within the limits can
    bring expected volatility down to 8%, choose the allowed trade with the
    lowest expected variance.

Implementation notes
* w_pre is ctx.holdings (the drifted weights at the decision date's close).
* "Current volatility" is the estimate at the decision date, applied to every
  return in the window.
* The correlation matrix uses the sessions on which all eligible funds have a
  return. D is floored at 1e-6. With fewer than 11 eligible funds, C is used
  directly.
* The optimisation is written as w = w_pre + buys - sells and solved with a
  deterministic log-barrier (interior-point) Newton method. A first phase
  lowers the variance until the volatility limit is met. If it cannot be met,
  that phase ends at the minimum-variance trade, which is returned.
* A holding above 10% must be sold by at least min(excess, 5 points). If these
  forced sales exceed the 20% turnover budget, they are scaled down.
* Weight changes and weights below 1e-6 are treated as zero.
* lookback = 501 closes gives the 500 daily returns.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_RETURNS = 126
SIGNAL_SESSIONS = 21
RISK_WINDOW = 500
VOL_HALF_LIFE = 42.0
CORR_HALF_LIFE = 126.0
CLIP = 4.0
FACTORS = 10
EM_TOL = 1e-6
EM_MAX_ITER = 500
D_FLOOR = 1e-6
ANNUAL = 252.0
COST = 0.0005
MAX_WEIGHT = 0.10
MAX_CHANGE = 0.05
MAX_TURNOVER = 0.20
MAX_VARIANCE = 0.08 ** 2

# Solver settings
START_T = 1e2
T_FACTOR = 10.0
GAP = 1e-8
NEWTON_MAX_ITER = 100
TINY = 1e-8
ZERO = 1e-6


def _factor_model(corr: np.ndarray) -> np.ndarray:
    """F F' + D fitted to ``corr`` by maximum-likelihood EM."""
    values, vectors = np.linalg.eigh(corr)
    loadings = vectors[:, -FACTORS:] * np.sqrt(np.clip(values[-FACTORS:], 0.0, None))
    diagonal = np.diag(corr)
    noise = np.maximum(diagonal - (loadings ** 2).sum(axis=1), D_FLOOR)
    identity = np.eye(FACTORS)
    for _ in range(EM_MAX_ITER):
        scaled = loadings / noise[:, None]
        post_cov = np.linalg.inv(identity + loadings.T @ scaled)
        beta = post_cov @ scaled.T
        cross = corr @ beta.T
        second = post_cov + beta @ cross
        new_loadings = np.linalg.solve(second, cross.T).T
        new_noise = np.maximum(diagonal - (new_loadings * cross).sum(axis=1), D_FLOOR)
        change_f = np.linalg.norm(new_loadings - loadings) / np.linalg.norm(loadings)
        change_d = np.linalg.norm(new_noise - noise) / np.linalg.norm(noise)
        loadings, noise = new_loadings, new_noise
        if change_f < EM_TOL and change_d < EM_TOL:
            break
    return loadings @ loadings.T + np.diag(noise)


def _covariance(returns: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Annualised covariance from a (sessions x funds) return array; also daily vols."""
    ages = np.arange(len(returns) - 1, -1, -1, dtype=float)

    present = ~np.isnan(returns)
    vol_weights = (0.5 ** (ages / VOL_HALF_LIFE))[:, None] * present
    squares = np.where(present, returns, 0.0) ** 2
    vols = np.sqrt((vol_weights * squares).sum(axis=0) / vol_weights.sum(axis=0))

    complete = present.all(axis=1)
    scaled = np.clip(returns[complete] / vols, -CLIP, CLIP)
    corr_weights = 0.5 ** (ages[complete] / CORR_HALF_LIFE)
    corr_weights = corr_weights / corr_weights.sum()
    moments = (scaled * corr_weights[:, None]).T @ scaled
    norms = np.sqrt(np.diag(moments))
    corr = moments / np.outer(norms, norms)

    model = _factor_model(corr) if len(vols) > FACTORS else corr
    return model * np.outer(vols, vols) * ANNUAL, vols


def _centre(
    x: np.ndarray,
    t: float,
    limits: np.ndarray,
    bounds: np.ndarray,
    base: np.ndarray,
    legs: np.ndarray,
    cov: np.ndarray,
    linear: np.ndarray | None,
) -> np.ndarray:
    """Damped Newton centring for one barrier level.

    Weights are ``base + legs @ x`` and the linear limits are ``limits @ x <= bounds``.
    ``linear`` is None to minimise variance; otherwise ``linear @ x`` is minimised
    subject also to the variance limit.
    """
    quad_hess = 2.0 * legs.T @ cov @ legs
    for _ in range(NEWTON_MAX_ITER):
        slack = bounds - limits @ x
        w = base + legs @ x
        marginal = cov @ w
        quad_grad = 2.0 * legs.T @ marginal
        grad = limits.T @ (1.0 / slack)
        hess = (limits.T / slack ** 2) @ limits
        room = MAX_VARIANCE - float(w @ marginal)
        if linear is None:
            grad = grad + t * quad_grad / MAX_VARIANCE
            hess = hess + t * quad_hess / MAX_VARIANCE
        else:
            grad = grad + t * linear + quad_grad / room
            hess = hess + quad_hess / room + np.outer(quad_grad, quad_grad) / room ** 2

        scale = 1.0 / np.sqrt(np.diag(hess))
        step = -scale * np.linalg.solve(hess * np.outer(scale, scale), scale * grad)
        decrement = -float(grad @ step)
        if decrement < TINY:
            break

        rate = limits @ step
        rising = rate > 0.0
        size = 1.0
        if rising.any():
            size = min(1.0, 0.99 * float(np.min(slack[rising] / rate[rising])))
        moved = legs @ step
        accepted = False
        while size > 1e-12 and not accepted:
            added = 2.0 * size * float(marginal @ moved) + size ** 2 * float(moved @ cov @ moved)
            if linear is None or added < room:
                change = -float(np.log1p(-size * rate / slack).sum())
                if linear is None:
                    change += t * added / MAX_VARIANCE
                else:
                    change += t * size * float(linear @ step) - float(np.log1p(-added / room))
                accepted = change <= -0.25 * size * decrement
            if not accepted:
                size *= 0.5
        if not accepted:
            break
        x = x + size * step
    return x


def _optimise(alpha: np.ndarray, cov: np.ndarray, previous: np.ndarray) -> np.ndarray:
    """New weights for the eligible funds under rules 9 to 11."""
    count = len(alpha)
    forced = np.clip(previous - MAX_WEIGHT, 0.0, MAX_CHANGE)
    if forced.sum() > MAX_TURNOVER:
        forced = forced * (MAX_TURNOVER / forced.sum())
    buy_width = np.minimum(MAX_CHANGE, np.maximum(MAX_WEIGHT - previous, 0.0))
    sell_width = np.maximum(np.minimum(MAX_CHANGE, previous) - forced, 0.0)

    base = previous - forced
    budget = MAX_TURNOVER - float(forced.sum())
    identity = np.eye(count)
    buys = buy_width > TINY
    sells = sell_width > TINY
    legs = np.hstack([identity[:, buys], -identity[:, sells]])
    width = np.concatenate([buy_width[buys], sell_width[sells]])
    size = len(width)
    if size == 0 or budget <= TINY:
        return base

    # limits @ x <= bounds: x >= 0, x <= width, turnover, fully invested at most.
    limits = np.vstack([-np.eye(size), np.eye(size), np.ones((1, size)), legs.sum(axis=0)[None, :]])
    bounds = np.concatenate([np.zeros(size), width, [budget, 1.0 - float(base.sum())]])

    # A strictly interior starting point: small sales, then smaller buys.
    is_buy = legs.sum(axis=0) > 0.0
    total_sell = float(width[~is_buy].sum())
    total_buy = float(width[is_buy].sum())
    sell_share = min(0.5, 0.4 * budget / total_sell) if total_sell > 0.0 else 0.0
    sold = sell_share * total_sell
    free = min(budget - sold, 1.0 - float(base.sum()) + sold)
    buy_share = min(0.5, 0.5 * free / total_buy) if total_buy > 0.0 else 0.0
    x = np.where(is_buy, buy_share, sell_share) * width
    if np.any(bounds - limits @ x <= 0.0):
        return base

    final_t = len(bounds) / GAP

    # Phase 1: reach the volatility limit, or end at the minimum-variance trade.
    t = START_T
    while True:
        w = base + legs @ x
        if float(w @ cov @ w) < MAX_VARIANCE * (1.0 - 1e-6):
            break
        if t > final_t * T_FACTOR:
            return w
        x = _centre(x, t, limits, bounds, base, legs, cov, None)
        t *= T_FACTOR

    # Phase 2: maximise alpha'w - cost * turnover within all limits.
    linear = COST - legs.T @ alpha
    t = START_T
    while True:
        x = _centre(x, t, limits, bounds, base, legs, cov, linear)
        if t >= final_t:
            break
        t *= T_FACTOR
    return base + legs @ x


class Strategy(BaseStrategy):
    universe = [
        "SPY", "QQQ", "VTV", "VUG", "MDY", "IWM", "SCHD", "USMV", "QUAL",
        "AGG", "TLT", "IEF", "TIP", "MUB", "LQD", "LQDH", "HYG",
        "BNDX", "EMB", "IAGG", "VWOB",
        "GLD", "SLV", "PPLT",
        "GBTC",
    ]
    rebalance = "M"
    lookback = RISK_WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        if len(prices) <= MIN_RETURNS:
            return target

        closes = prices[self.universe]
        returns = closes.pct_change(fill_method=None).iloc[1:].iloc[-RISK_WINDOW:]
        alpha = np.log(closes.iloc[-1] / closes.iloc[-1 - SIGNAL_SESSIONS])
        enough = returns.count() >= MIN_RETURNS
        moving = returns.abs().sum() > 0.0
        eligible = [t for t in self.universe if enough[t] and moving[t] and np.isfinite(alpha[t])]
        if not eligible:
            return target

        cov, _ = _covariance(returns[eligible].to_numpy(dtype=float))
        previous = np.array([max(float(ctx.holdings.get(t, 0.0)), 0.0) for t in eligible])
        new = _optimise(alpha[eligible].to_numpy(dtype=float), cov, previous)

        new = np.where(np.abs(new - previous) < ZERO, previous, new)
        new = np.where(new < ZERO, 0.0, new)
        for ticker, weight in zip(eligible, new):
            target[ticker] = float(weight)
        return target

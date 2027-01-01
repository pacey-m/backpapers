"""Beta-tilted single-index score with forecast-band rebalancing (top 13 S&P 500).

Paper: Varner, J. D. (2026), "Interpretable Allocation and Model-Predictive
Rebalancing of Equity Portfolios, Tested on Real and Synthetic Markets".
arXiv:2611.03022

Rules (meta.json "rules"):
1. Run every session after the close, using only data up to that day, and trade
   at the next session's close. SPY is the market and is never held. Daily
   growth rate g = 252 x ln(close / previous close). Eligible stocks are current
   S&P 500 members with all of the last 253 closes.
2. For each eligible stock, fit g_i = alpha_i + beta_i x g_SPY by weighted least
   squares with an intercept over the last 252 growth rates. The weight of an
   observation k sessions old is 2^(-k/63).
3. g_M is the exponential moving average of SPY's daily growth rate with a span
   of 252 sessions. The market state is xi = -21.23 x (EMA21 / EMA63 - 1), on
   SPY's close. Use all SPY history available for these averages.
4. gamma_i = tanh((alpha_i + beta_i x g_M) / max(|beta_i|, 0.1)^xi).
5. A pick selects the 13 eligible stocks with the highest gamma across the whole
   universe. Ties are broken by ticker.
6. At a re-plan, among the picked names with gamma > 0 (recomputed that day),
   choose weights that maximise the sum of gamma_i x ln(w_i). Picked names with
   gamma <= 0 get zero. If no picked name has positive gamma, hold all cash.
7. Limits: w_i >= 0; sum of w_i <= 1; each w_i <= 1.5/13; sqrt(w' Sigma w) <=
   2.741. Weights of 0.1% or less are set to zero. The remainder stays in cash.
   If the optimisation fails, keep the current holdings.
8. Sigma = s_M^2 x beta beta' + Omega. s_M^2 is the exponentially weighted
   variance (half-life 63) of SPY's daily growth rate. Omega is the unshrunk
   sample covariance of the residuals over the last 126 sessions, using the
   decision day's alpha and beta.
9. At each re-plan on day t, forecast the new book over the next 21 sessions
   with a multi-asset geometric Brownian motion (daily log-price steps normal
   with mean mu_i/252 and covariance Sigma/252^2, mu_i = alpha_i + beta_i x
   g_M): mean and standard deviation of value relative to t for tau = 1..21,
   with uninvested cash held flat.
10. Each session, update value and its running peak, let tau be the sessions
    since the last re-plan, and re-plan if any of these holds, checked in order:
    (a) value is more than 8% below the peak (the peak is then reset to the
    current value); (b) tau >= 21; (c) for tau from 1 to 20, value lies outside
    forecast mean +/- 1.96 standard deviations (a band exit). If the last re-plan
    left only cash there is no band. With no re-plan, make no trade.
11. Pick the names on the first day, then 21 sessions after the previous pick,
    and at every band exit. Between picks, re-plans reuse the same names. If a
    scheduled pick changes the set of names on a day with no trigger, re-plan.
12. The controller restarts on the first session of each calendar year: value
    and peak are reset, and a fresh pick and re-plan are made. The state on any
    day is rebuilt by replaying these rules from that restart.

Implementation notes
* The replay uses the members on the decision date and ignores costs. A re-plan
  at t0 takes effect in the replayed book at the close of t0+1; before that the
  old book applies (cash at the yearly restart). A held stock with a missing
  price keeps its last price.
* Weights are returned only when the replay re-plans on the decision date. If
  nothing is held (for example on the first backtest call), the replay's latest
  target weights are returned.
* The first trigger that holds names the re-plan, so only a re-plan caused by
  (c) counts as a band exit (and forces a pick).
* lookback is 500 rows, the most the index data supports. In the last few
  sessions of a year, the first replayed days have slightly fewer than 252
  growth rates; the fit and eligibility then use all the rows there are.
* All exponential averages use normalised weights (pandas default), and start at
  the first row of the window. s_M^2 uses the same 252-session window and
  weights as the regression, with no degrees-of-freedom correction.
* Optimiser: if the budget-and-cap solution already meets the volatility limit
  it is exact; otherwise a log-barrier Newton method solves the full problem. If
  it fails, nothing is traded, the 21-session clock restarts and there is no
  band until the next re-plan.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
ANNUAL = 252.0
FIT_WINDOW = 252
HALF_LIFE = 63.0
OMEGA_WINDOW = 126
GM_SPAN = 252
EMA_FAST = 21
EMA_SLOW = 63
STATE_GAIN = -21.23
BETA_FLOOR = 0.1
N_PICK = 13
CAP = 1.5 / N_PICK
VOL_CAP = 2.741
MIN_WEIGHT = 0.001
HORIZON = 21
PICK_EVERY = 21
MAX_DRAWDOWN = 0.08
BAND_Z = 1.96


def _fit(growth: np.ndarray, market: np.ndarray, day: int, cols: np.ndarray):
    """Weighted single-index fit on row ``day`` for the eligible stocks in ``cols``."""
    n = min(FIT_WINDOW, day)
    if n < OMEGA_WINDOW or len(cols) == 0:
        return None
    y = growth[day - n + 1 : day + 1][:, cols]
    eligible = np.isfinite(y).all(axis=0)
    if not eligible.any():
        return None
    y = y[:, eligible]
    x = market[day - n + 1 : day + 1]
    w = 0.5 ** (np.arange(n - 1, -1, -1) / HALF_LIFE)
    w = w / w.sum()
    x_mean = float(w @ x)
    x_dev = x - x_mean
    var_m = float(w @ (x_dev ** 2))
    if not var_m > 0.0:
        return None
    beta = (w * x_dev) @ y / var_m
    alpha = w @ y - beta * x_mean
    return cols[eligible], alpha, beta, var_m, y, x


def _score(alpha: np.ndarray, beta: np.ndarray, g_m: float, xi: float) -> np.ndarray:
    return np.tanh((alpha + beta * g_m) / np.maximum(np.abs(beta), BETA_FLOOR) ** xi)


def _barrier(w: np.ndarray, t: float, g: np.ndarray, s: np.ndarray) -> float:
    budget = 1.0 - w.sum()
    room = CAP - w
    risk = 1.0 - w @ s @ w
    if budget <= 0.0 or risk <= 0.0 or w.min() <= 0.0 or room.min() <= 0.0:
        return np.inf
    return float(-(t * g + 1.0) @ np.log(w) - np.log(budget) - np.log(room).sum() - np.log(risk))


def _optimise(gamma: np.ndarray, sigma: np.ndarray) -> np.ndarray | None:
    """Maximise sum(gamma ln w) under the budget, per-name and volatility limits."""
    n = len(gamma)
    g = gamma / gamma.sum()

    # Exact solution without the volatility limit (water-filling).
    capped = np.zeros(n, dtype=bool)
    w = np.full(n, CAP)
    while not capped.all():
        free = ~capped
        left = 1.0 - CAP * capped.sum()
        w = np.where(capped, CAP, left * g / g[free].sum())
        over = free & (w > CAP)
        if not over.any():
            break
        capped = capped | over
        w = np.where(capped, CAP, w)
    if w @ sigma @ w <= VOL_CAP ** 2:
        return w

    # The volatility limit binds: log-barrier Newton method from a feasible point.
    s = sigma / VOL_CAP ** 2
    w = np.full(n, 0.5 * min(CAP, 1.0 / n, 1.0 / float(np.sqrt(s.sum()))))
    t = 10.0
    try:
        while t <= 1e8:
            for _ in range(50):
                budget = 1.0 - w.sum()
                room = CAP - w
                sw = s @ w
                risk = 1.0 - w @ sw
                grad = -(t * g + 1.0) / w + 1.0 / budget + 1.0 / room + 2.0 * sw / risk
                hess = (
                    np.diag((t * g + 1.0) / w ** 2 + 1.0 / room ** 2)
                    + 1.0 / budget ** 2
                    + 2.0 * s / risk
                    + 4.0 * np.outer(sw, sw) / risk ** 2
                )
                step = -np.linalg.solve(hess, grad)
                decrement = float(-(grad @ step))
                if not decrement > 1e-8:
                    break
                current = _barrier(w, t, g, s)
                size = 1.0
                while size > 1e-10 and _barrier(w + size * step, t, g, s) > current - 0.25 * size * decrement:
                    size *= 0.5
                if size <= 1e-10:
                    break
                w = w + size * step
            t *= 20.0
    except np.linalg.LinAlgError:
        return None
    if not np.isfinite(w).all():
        return None
    return w


def _forecast(w: np.ndarray, mu: np.ndarray, sigma: np.ndarray):
    """Mean and standard deviation of relative book value for tau = 1..HORIZON."""
    dt = 1.0 / ANNUAL
    taus = np.arange(1, HORIZON + 1, dtype=float)
    growth = np.exp(np.outer(taus, mu * dt + 0.5 * np.diag(sigma) * dt ** 2))
    legs = w * growth
    excess = np.expm1(taus[:, None, None] * sigma * dt ** 2)
    mean = legs.sum(axis=1) + (1.0 - w.sum())
    var = np.einsum("ti,tij,tj->t", legs, excess, legs)
    return mean, np.sqrt(np.maximum(var, 0.0))


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "D"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        names = sorted(c for c in prices.columns if c != MARKET)
        if not names:
            return None
        closes = prices[names]
        raw = closes.to_numpy(dtype=float)
        filled = closes.ffill().to_numpy(dtype=float)
        growth = np.full(raw.shape, np.nan)
        growth[1:] = ANNUAL * np.diff(np.log(raw), axis=0)

        spy = prices[MARKET]
        spy_growth = ANNUAL * np.log(spy / spy.shift(1))
        market = spy_growth.to_numpy(dtype=float)
        g_m = spy_growth.ewm(span=GM_SPAN).mean().to_numpy(dtype=float)
        fast = spy.ewm(span=EMA_FAST).mean().to_numpy(dtype=float)
        slow = spy.ewm(span=EMA_SLOW).mean().to_numpy(dtype=float)
        xi = STATE_GAIN * (fast / slow - 1.0)

        all_cols = np.arange(len(names))
        start = int(np.flatnonzero(prices.index.year == ctx.date.year)[0])
        last = len(prices) - 1

        shares: dict[int, float] = {}
        cash = 1.0
        value = 1.0
        peak = 1.0
        value_at_plan = 1.0
        pending: dict[int, float] | None = None
        target: dict[int, float] = {}
        band = None
        picks: list[int] = []
        last_plan = start
        last_pick = start
        planned: dict[int, float] | None = None

        for day in range(start, last + 1):
            replan = day == start
            pick = day == start
            scheduled = False
            if day > start:
                value = cash + sum(q * filled[day, c] for c, q in shares.items())
                if pending is not None:
                    shares = {c: wt * value / filled[day, c] for c, wt in pending.items()}
                    cash = value * (1.0 - sum(pending.values()))
                    pending = None
                peak = max(peak, value)
                tau = day - last_plan
                band_exit = False
                if value < (1.0 - MAX_DRAWDOWN) * peak:
                    replan = True
                    peak = value
                elif tau >= HORIZON:
                    replan = True
                elif band is not None:
                    mean, sd = band
                    if abs(value / value_at_plan - mean[tau - 1]) > BAND_Z * sd[tau - 1]:
                        replan = True
                        band_exit = True
                scheduled = day - last_pick >= PICK_EVERY
                pick = scheduled or band_exit

            if pick:
                new_picks: list[int] = []
                fit = _fit(growth, market, day, all_cols)
                if fit is not None:
                    cols, alpha, beta = fit[0], fit[1], fit[2]
                    gamma = _score(alpha, beta, g_m[day], xi[day])
                    # Columns are in ticker order, so a stable sort breaks ties by ticker.
                    order = np.argsort(-gamma, kind="stable")[:N_PICK]
                    new_picks = [int(cols[i]) for i in order if np.isfinite(gamma[i])]
                if scheduled and set(new_picks) != set(picks):
                    replan = True
                picks = new_picks
                last_pick = day

            planned = None
            if not replan:
                continue

            last_plan = day
            value_at_plan = value
            band = None
            book: dict[int, float] = {}
            fit = _fit(growth, market, day, np.array(sorted(picks), dtype=int))
            if fit is not None:
                cols, alpha, beta, var_m, y, x = fit
                gamma = _score(alpha, beta, g_m[day], xi[day])
                keep = gamma > 0.0
                if keep.any():
                    cols, alpha, beta, gamma = cols[keep], alpha[keep], beta[keep], gamma[keep]
                    resid = y[-OMEGA_WINDOW:][:, keep] - alpha - np.outer(x[-OMEGA_WINDOW:], beta)
                    sigma = var_m * np.outer(beta, beta) + np.atleast_2d(np.cov(resid, rowvar=False))
                    w = _optimise(gamma, sigma)
                    if w is None:
                        continue
                    w = np.where(w > MIN_WEIGHT, w, 0.0)
                    book = {int(c): float(wt) for c, wt in zip(cols, w) if wt > 0.0}
                    if book:
                        band = _forecast(w, alpha + beta * g_m[day], sigma)
            pending = book
            target = book
            planned = book

        if planned is not None:
            return {names[c]: wt for c, wt in planned.items()}
        if not ctx.holdings and target:
            return {names[c]: wt for c, wt in target.items()}
        return None

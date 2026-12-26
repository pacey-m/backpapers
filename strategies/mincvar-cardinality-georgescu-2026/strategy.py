"""Ten-stock minimum-CVaR portfolio from volatility-filtered scenarios.

Paper: Georgescu, I. A. and Kinnunen, J. (2026), "Asymmetric Tail Dependence and
Metaheuristic Portfolio Optimisation: An R-Vine Copula Scenario Approach with
Cardinality Constraints", Symmetry. doi:10.3390/sym0004734940

Rules (meta.json "rules"):
1. Rebalance on the last session of March, June, September and December. Also
   build the portfolio on the first month-end call if nothing is held yet. On all
   other month-ends return no change.
2. Eligible stocks are the S&P 500 members on the decision date with 501
   consecutive non-missing adjusted closes ending on that date, giving 500 daily
   simple returns.
3. Candidate set: the 50 eligible stocks with the lowest standard deviation of
   daily returns over the last 250 sessions (ties broken by ticker,
   alphabetically).
4. For each candidate, fit an AR(1) by ordinary least squares on the 500 returns,
   r_t = c + phi * r_(t-1) + e_t, which gives 499 residuals.
5. Filter the residuals with a GJR-GARCH(1,1) variance with fixed parameters:
   h_t = omega + (0.03 + 0.08 * I[e_(t-1) < 0]) * e_(t-1)^2 + 0.90 * h_(t-1),
   with omega = 0.03 * var(e) and the first h equal to var(e). Standardise as
   z_t = e_t / sqrt(h_t).
6. Build 499 joint one-day-ahead scenarios. Scenario s of a stock is
   c + phi * (latest return) + sqrt(h_next) * z_s, where h_next is the variance
   forecast for the next session. Use the same date s for all stocks, so the
   empirical cross-stock dependence is kept.
7. Portfolio CVaR at 95% is the average of the 25 largest scenario losses (ceil of
   5% of 499), where the loss is minus the weighted sum of the scenario returns.
8. Step 1: minimise CVaR over all 50 candidates with weights between 0 and 0.20
   that sum to 1, using projected subgradient descent.
9. Step 2 (cardinality limit): keep the 10 stocks with the largest step 1 weights
   and minimise CVaR again over these 10 only, with each weight between 0.02 and
   0.20 and the weights summing to 1.
10. Hold the 10 resulting long-only weights until the next quarterly rebalance.
    There is no leverage and no short position. If fewer than 50 stocks are
    eligible, use all eligible ones as candidates; if fewer than 10 are eligible,
    hold cash.

Implementation notes
* "Nothing is held yet" is read from ctx.holdings. The engine's one forced first
  decision (usually not a month-end) therefore builds the portfolio too.
* var(e) is the population variance (ddof = 0). Stocks whose var(e) is zero or
  not finite are removed from the eligible set before candidates are chosen.
* Subgradient descent: start from equal weights, 1000 iterations, unit-norm
  subgradient, step 0.05 / sqrt(k), projection after each step (bisection on the
  shift), and the iterate with the lowest CVaR seen is returned.
* Columns are sorted by ticker and all sorts are stable, so ties are broken
  alphabetically (and by scenario date within the tail).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

QUARTER_END_MONTHS = (3, 6, 9, 12)
CLOSES_NEEDED = 501
VOL_WINDOW = 250
N_CANDIDATES = 50
N_HOLDINGS = 10

ALPHA = 0.03
GAMMA = 0.08
BETA = 0.90
OMEGA_SHARE = 0.03

TAIL_SHARE = 0.05
STEP1_MIN_WEIGHT = 0.0
STEP2_MIN_WEIGHT = 0.02
MAX_WEIGHT = 0.20

ITERATIONS = 1000
STEP_SIZE = 0.05
BISECTIONS = 60


def project(v: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """Projection of v onto {lo <= w <= hi, sum(w) = 1}."""
    tau_low = float(v.min()) - hi
    tau_high = float(v.max()) - lo
    for _ in range(BISECTIONS):
        tau = 0.5 * (tau_low + tau_high)
        if np.minimum(np.maximum(v - tau, lo), hi).sum() > 1.0:
            tau_low = tau
        else:
            tau_high = tau
    return np.minimum(np.maximum(v - 0.5 * (tau_low + tau_high), lo), hi)


def tail_of(w: np.ndarray, scenarios: np.ndarray, n_tail: int) -> tuple[float, np.ndarray]:
    """CVaR of portfolio w and the indices of its worst-loss scenarios."""
    losses = -(scenarios @ w)
    worst = np.argsort(-losses, kind="stable")[:n_tail]
    return float(losses[worst].mean()), worst


def min_cvar(scenarios: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """Weights in [lo, hi] summing to 1 that minimise CVaR (projected subgradient)."""
    n_scenarios, n_assets = scenarios.shape
    n_tail = math.ceil(TAIL_SHARE * n_scenarios)
    w = np.full(n_assets, 1.0 / n_assets)
    cvar, worst = tail_of(w, scenarios, n_tail)
    best_w, best_cvar = w, cvar
    for k in range(1, ITERATIONS + 1):
        gradient = -scenarios[worst].mean(axis=0)
        norm = float(np.linalg.norm(gradient))
        if norm == 0.0:
            break
        w = project(w - STEP_SIZE / math.sqrt(k) * gradient / norm, lo, hi)
        cvar, worst = tail_of(w, scenarios, n_tail)
        if cvar < best_cvar:
            best_w, best_cvar = w, cvar
    return best_w


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = CLOSES_NEEDED

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        quarter_end = ctx.is_month_end and ctx.date.month in QUARTER_END_MONTHS
        if ctx.holdings and not quarter_end:
            return None

        if len(prices) < CLOSES_NEEDED:
            return {}
        window = prices.iloc[-CLOSES_NEEDED:]
        complete = window.notna().all(axis=0)
        tickers = sorted(window.columns[complete.to_numpy()])
        if len(tickers) < N_HOLDINGS:
            return {}

        closes = window[tickers].to_numpy(dtype=float)
        returns = closes[1:] / closes[:-1] - 1.0

        # AR(1) by OLS for every eligible stock.
        x = returns[:-1]
        y = returns[1:]
        x_dev = x - x.mean(axis=0)
        y_dev = y - y.mean(axis=0)
        with np.errstate(divide="ignore", invalid="ignore"):
            phi = (x_dev * y_dev).sum(axis=0) / (x_dev ** 2).sum(axis=0)
        const = y.mean(axis=0) - phi * x.mean(axis=0)
        resid = y - const - phi * x
        var_e = resid.var(axis=0)

        usable = np.flatnonzero(np.isfinite(var_e) & (var_e > 0.0))
        if len(usable) < N_HOLDINGS:
            return {}

        # Least volatile candidates, then back in alphabetical order.
        vol = returns[-VOL_WINDOW:][:, usable].std(axis=0, ddof=1)
        chosen = np.sort(usable[np.argsort(vol, kind="stable")[:N_CANDIDATES]])

        # GJR-GARCH filter and one-day-ahead scenarios.
        e = resid[:, chosen]
        omega = OMEGA_SHARE * var_e[chosen]
        h = np.empty_like(e)
        h[0] = var_e[chosen]
        for t in range(1, len(e)):
            h[t] = omega + (ALPHA + GAMMA * (e[t - 1] < 0.0)) * e[t - 1] ** 2 + BETA * h[t - 1]
        h_next = omega + (ALPHA + GAMMA * (e[-1] < 0.0)) * e[-1] ** 2 + BETA * h[-1]
        z = e / np.sqrt(h)
        mean_next = const[chosen] + phi[chosen] * returns[-1, chosen]
        scenarios = mean_next + np.sqrt(h_next) * z

        # Step 1: all candidates. Step 2: the largest holdings only.
        first = min_cvar(scenarios, STEP1_MIN_WEIGHT, MAX_WEIGHT)
        keep = np.sort(np.argsort(-first, kind="stable")[:N_HOLDINGS])
        final = min_cvar(scenarios[:, keep], STEP2_MIN_WEIGHT, MAX_WEIGHT)

        return {tickers[int(chosen[i])]: float(w) for i, w in zip(keep, final)}

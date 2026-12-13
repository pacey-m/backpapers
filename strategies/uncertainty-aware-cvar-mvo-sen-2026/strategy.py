"""Adaptive uncertainty-aware multi-asset optimisation (mean-variance-CVaR
with an uncertainty penalty).

Paper: Sen, J. and Dasgupta, S. (2026), "Adaptive Uncertainty Aware Portfolio
Optimization", SSRN. doi:10.2139/ssrn.7740120

Rules (meta.json "rules"):
1. Universe: SPY, EFA, EEM, IEF, TLT, LQD, GLD, DBC, VNQ. Decisions are taken on
   the last session of each month using daily adjusted closes up to and
   including that day. Daily returns are simple close-to-close returns.
2. Return forecast: for each ETF and each horizon h in {63, 126, 252} sessions,
   compute m_h = (mean daily return over the last h sessions) x 252. The
   forecast is mu = mean of the three m_h values.
3. Forecast uncertainty: u = population standard deviation of the three m_h
   values. The uncertainty-adjusted forecast is mu_adj = mu - 1.0 * u.
4. Market state: flag A = 1 if SPY's close is below its 200-session simple
   moving average, else 0. Flag B = 1 if SPY's 21-session realised volatility
   (std of daily returns x sqrt(252)) is above the median of its rolling
   21-session realised volatility over the last 252 sessions, else 0. The
   stress probability is p = (A + B) / 2, so p is 0, 0.5 or 1.
5. Risk aversion: lambda = 4 x (1 + 2p). The CVaR penalty weight is
   beta = 1 x (1 + p).
6. Covariance: Sigma = annualised (x252) sample covariance of the last 252
   daily returns, shrunk 50% toward its own diagonal:
   Sigma_s = 0.5 Sigma + 0.5 diag(Sigma).
7. CVaR term: using the last 252 daily return vectors as scenarios, the
   portfolio CVaR95(w) is minus the mean of the worst 5% of daily portfolio
   returns (the 13 worst days), multiplied by sqrt(252).
8. Objective to maximise over w: mu_adj'w - (lambda/2) w'Sigma_s w
   - beta CVaR95(w) - 0.001 sum|w - w_prev|, where w_prev are the current
   weights (a 10 bps turnover penalty).
9. Constraints: long-only, each weight between 0 and 0.40, weights summing to 1.
10. Solve by projected (sub)gradient ascent: start from equal weights, run 500
    iterations with step 0.05 / sqrt(k) at iteration k, and project onto the
    capped simplex after each step. The CVaR subgradient is minus the average
    of the worst-5% scenario return vectors x sqrt(252). The turnover
    subgradient is -0.001 sign(w - w_prev). Keep the iterate with the highest
    objective value.
11. Adaptive risk budget: the volatility target is 10% x (1 - 0.5p). Compute
    the ex-ante volatility sqrt(w'Sigma_s w) of the optimised weights. If it
    exceeds the target, scale all weights by target / volatility; the
    remainder stays in uninvested cash, which earns nothing.
12. Uncertainty-sensitive rebalancing: if the L1 distance between the new
    scaled target and current holdings is below 0.10, return no change.
    Otherwise trade fully to the new target.

Implementation notes
* One 252-row window of daily returns is used for m_252, the covariance and
  the CVaR scenarios. The covariance uses ddof = 1 (sample covariance).
* Flag B: the rolling 21-session volatility uses the sample std (ddof = 1);
  the median is taken over its last 252 values (today's included), and the
  current value must be strictly above it.
* w_prev is ctx.holdings (actual, drifted, possibly vol-scaled weights; zero
  for tickers not held). The optimiser still works on fully invested weights.
* The starting point (equal weights) counts as a candidate iterate.
* Worst-13 scenarios are chosen with a stable sort for determinism.
* Capped-simplex projection: bisection on a shift tau with
  w = clip(v - tau, 0, cap) so that sum(w) = 1.
* ETFs without a full window of prices are dropped (the cap stays 0.40
  unless fewer than 3 remain, then 1/n). If SPY lacks the history for the
  market state, or no ETF is usable, the strategy returns no change.
* lookback = 300 sessions: the rolling-volatility median needs 252 + 20
  returns (273 prices), the 200-session SMA and 252-return window fit inside.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZONS = (63, 126, 252)
WINDOW = 252
ANN = 252.0
UNCERTAINTY_PENALTY = 1.0
SMA_LEN = 200
VOL_LEN = 21
VOL_MEDIAN_LEN = 252
LAMBDA0 = 4.0
BETA0 = 1.0
SHRINK = 0.5
N_TAIL = 13
TURNOVER_COST = 0.001
CAP = 0.40
ITERATIONS = 500
STEP0 = 0.05
VOL_TARGET = 0.10
NO_TRADE_BAND = 0.10


def _project_capped_simplex(v: np.ndarray, cap: float) -> np.ndarray:
    lo = float(v.min()) - cap
    hi = float(v.max())
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        s = float(np.clip(v - mid, 0.0, cap).sum())
        if abs(s - 1.0) < 1e-10:
            lo = hi = mid
            break
        if s > 1.0:
            lo = mid
        else:
            hi = mid
    return np.clip(v - 0.5 * (lo + hi), 0.0, cap)


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "IEF", "TLT", "LQD", "GLD", "DBC", "VNQ"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        rets_all = prices.pct_change().iloc[1:]
        if len(rets_all) < VOL_LEN - 1 + VOL_MEDIAN_LEN or len(prices) < SMA_LEN:
            return None

        # Market state from SPY.
        spy = prices["SPY"]
        spy_r = rets_all["SPY"]
        if spy.iloc[-SMA_LEN:].isna().any() or spy_r.iloc[-(VOL_LEN - 1 + VOL_MEDIAN_LEN):].isna().any():
            return None
        flag_a = 1.0 if float(spy.iloc[-1]) < float(spy.iloc[-SMA_LEN:].mean()) else 0.0
        rv = spy_r.rolling(VOL_LEN).std() * math.sqrt(ANN)
        flag_b = 1.0 if float(rv.iloc[-1]) > float(rv.iloc[-VOL_MEDIAN_LEN:].median()) else 0.0
        p = (flag_a + flag_b) / 2.0
        lam = LAMBDA0 * (1.0 + 2.0 * p)
        beta = BETA0 * (1.0 + p)

        # Usable assets: a full 252-return window.
        window = rets_all.iloc[-WINDOW:]
        assets = [t for t in self.universe if not window[t].isna().any()]
        n = len(assets)
        if n == 0:
            return None
        cap = CAP if n >= 3 else 1.0 / n
        R = window[assets].to_numpy(dtype=float)

        # Forecasts and uncertainty.
        m = np.array([R[-h:].mean(axis=0) * ANN for h in HORIZONS])
        mu_adj = m.mean(axis=0) - UNCERTAINTY_PENALTY * m.std(axis=0, ddof=0)

        # Shrunk covariance.
        sigma = np.cov(R, rowvar=False, ddof=1).reshape(n, n) * ANN
        sigma_s = SHRINK * sigma + (1.0 - SHRINK) * np.diag(np.diag(sigma))

        w_prev = np.array([float(ctx.holdings.get(t, 0.0)) for t in assets])
        sqrt_ann = math.sqrt(ANN)

        def objective(w: np.ndarray) -> tuple[float, np.ndarray]:
            port = R @ w
            idx = np.argsort(port, kind="stable")[:N_TAIL]
            cvar = -float(port[idx].mean()) * sqrt_ann
            obj = (float(mu_adj @ w) - 0.5 * lam * float(w @ sigma_s @ w)
                   - beta * cvar - TURNOVER_COST * float(np.abs(w - w_prev).sum()))
            grad = (mu_adj - lam * (sigma_s @ w)
                    + beta * R[idx].mean(axis=0) * sqrt_ann
                    - TURNOVER_COST * np.sign(w - w_prev))
            return obj, grad

        w = np.full(n, 1.0 / n)
        best_obj, grad = objective(w)
        best_w = w.copy()
        for k in range(1, ITERATIONS + 1):
            w = _project_capped_simplex(w + (STEP0 / math.sqrt(k)) * grad, cap)
            obj, grad = objective(w)
            if obj > best_obj:
                best_obj, best_w = obj, w.copy()

        # Adaptive volatility budget.
        target_vol = VOL_TARGET * (1.0 - 0.5 * p)
        vol = math.sqrt(max(float(best_w @ sigma_s @ best_w), 0.0))
        if vol > target_vol and vol > 0.0:
            best_w = best_w * (target_vol / vol)

        target = {t: 0.0 for t in self.universe}
        for t, x in zip(assets, best_w):
            target[t] = float(x)

        # No-trade band.
        dist = sum(abs(target[t] - float(ctx.holdings.get(t, 0.0))) for t in self.universe)
        if dist < NO_TRADE_BAND:
            return None
        return target

"""Optimal entry/exit thresholds under an exponential OU model (XOU switching).

Paper: Leung, T., Li, X. and Wang, Z. (2015), "Optimal Multiple Trading Times
Under the Exponential OU Model with Transaction Costs", Stochastic Models
31(4), 554-577. doi:10.1080/15326349.2015.1058717 (arXiv:1504.04682)

Rules (meta.json "rules"):
1. Universe: GLD, SLV, USO, EWA, EWC, XLE, XLU, VNQ. Each ETF is handled
   independently. Each position is long only, with a slice of 1/8 of NAV; the
   remaining capital stays in cash.
2. Every session, for each ETF, take the last 500 daily closes. Let
   x_t = ln(P_t / P_ref), where P_ref is the geometric mean of those 500 closes.
   The model price is xi = exp(x), so xi is about 1.
3. Estimate the OU parameters on x with an AR(1) regression
   x_{t+1} = alpha + beta*x_t + e, using dt = 1 session. Then mu = -ln(beta),
   theta = alpha/(1-beta), and sigma^2 = var(e) * 2*mu/(1-beta^2). If beta is
   not in (0,1), the ETF is not eligible: stay flat, or exit if already held.
4. Set r = 0.05/252 per session and cs = cb = 0.001.
5. Compute F(x) = int_0^inf u^(r/mu-1) exp(sqrt(2mu/sigma^2)*(x-theta)*u - u^2/2) du
   and G(x) the same with (theta-x). Use numerical integration on a grid of u,
   and finite differences for F' and G'.
6. Exit level b*: solve exp(b)*F(b) = (exp(b)-cs)*F'(b) for b on a grid of
   log-price levels. Take the root above ln(cs).
7. Entry level d: on the same grid, find the pair d < b that jointly satisfies
   the switching equations (3.17) and (3.18), by grid search minimising the sum
   of squared residuals. If no valid d < b is found, use
   d = theta - 0.5*stationary std, where the stationary std is sigma/sqrt(2*mu).
8. Entry: if flat and the current x <= d (and d < b), buy at a weight of 1/8.
9. Exit: if held and the current x >= b, sell. Otherwise keep the position
   unchanged. A held position is exited only on x >= b, or if the ETF becomes
   ineligible.
10. Expect the portfolio to be in cash a large share of the time.

Implementation notes
* The x grid is theta + std * z with z = -5..5 (201 points), where std is the
  stationary std. On it sqrt(2mu/sigma^2)*(x-theta) = z, so G(x) = F evaluated
  at -z, i.e. G is F reversed on this symmetric grid.
* The integral has an integrable singularity u^(r/mu-1) at 0. It is computed on
  a log-spaced grid of 2000 points for u in [1e-8, 12] (trapezoid rule in
  s = ln u, where u^(a-1) du = u^a ds), plus the analytic head
  int_0^1e-8 u^(a-1)(1 + z u) du. F' and G' are finite differences in x.
* b is the lowest sign change of exp(b)F(b) - (exp(b)-cs)F'(b) on the grid above
  ln(cs), refined by linear interpolation; no root on the grid -> ineligible.
* Reading of rule 7: b is fixed at b* from rule 6 (the fallback replaces only
  d), and d is searched over grid points below b. "Valid" means the minimum of
  the squared residuals is finite and lies strictly inside the searched range
  (a minimum on the range's edge is not a solution of the equations).
* var(e) is the population variance of the AR(1) residuals (ddof = 0).
* An ETF is ineligible if it lacks 500 positive, non-missing closes.
* Positions are read from ctx.holdings. Tickers without a signal get None
  (kept as they are); with no signal at all the method returns None.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 500
SLICE = 1.0 / 8.0
R = 0.05 / 252.0
CS = 0.001
CB = 0.001
N_STD = 5.0
NX = 201
NU = 2000
U_MIN = 1e-8
U_MAX = 12.0
FALLBACK_K = 0.5


def _f_integral(a: float, z: np.ndarray) -> np.ndarray:
    """int_0^U_MAX u^(a-1) exp(z u - u^2/2) du for each z."""
    s = np.linspace(math.log(U_MIN), math.log(U_MAX), NU)
    u = np.exp(s)
    integrand = np.exp(a * s[None, :] + z[:, None] * u[None, :] - 0.5 * u[None, :] ** 2)
    body = np.trapezoid(integrand, s, axis=1)
    head = U_MIN ** a / a + z * U_MIN ** (a + 1.0) / (a + 1.0)
    return head + body


def _levels(closes: np.ndarray) -> tuple[float, float, float] | None:
    """Return (current x, entry level d, exit level b), or None if ineligible."""
    logp = np.log(closes)
    x = logp - logp.mean()
    x0, x1 = x[:-1], x[1:]
    m0, m1 = x0.mean(), x1.mean()
    var0 = float(((x0 - m0) ** 2).mean())
    if not var0 > 0.0:
        return None
    beta = float(((x0 - m0) * (x1 - m1)).mean()) / var0
    if not 0.0 < beta < 1.0:
        return None
    alpha = m1 - beta * m0
    resid = x1 - alpha - beta * x0
    mu = -math.log(beta)
    theta = alpha / (1.0 - beta)
    sigma2 = float(resid.var()) * 2.0 * mu / (1.0 - beta ** 2)
    if not (sigma2 > 0.0 and mu > 0.0):
        return None
    std = math.sqrt(sigma2 / (2.0 * mu))

    z = np.linspace(-N_STD, N_STD, NX)
    xg = theta + std * z
    with np.errstate(all="ignore"):
        F = _f_integral(R / mu, z)
        G = F[::-1].copy()
        Fp = np.gradient(F, xg)
        Gp = np.gradient(G, xg)
        ex = np.exp(xg)

        # Exit level b*: root of e^b F(b) - (e^b - cs) F'(b) above ln(cs).
        H = ex * F - (ex - CS) * Fp
        if not np.all(np.isfinite(H)):
            return None
        change = (np.sign(H[:-1]) * np.sign(H[1:]) <= 0) & (H[:-1] != H[1:])
        change &= xg[:-1] > math.log(CS)
        idx = np.flatnonzero(change)
        if len(idx) == 0:
            return None
        i = int(idx[0])
        b = float(xg[i] - H[i] * (xg[i + 1] - xg[i]) / (H[i + 1] - H[i]))

        # Entry level d: grid search on the switching equations with b fixed.
        Fb, Fpb = np.interp(b, xg, F), np.interp(b, xg, Fp)
        Gb, Gpb = np.interp(b, xg, G), np.interp(b, xg, Gp)
        eb = math.exp(b)
        Wb = Fpb * Gb - Fb * Gpb
        rhs17 = (eb * Gb - (eb - CS) * Gpb) / Wb
        rhs18 = (eb * Fb - (eb - CS) * Fpb) / Wb
        W = Fp * G - F * Gp
        lhs17 = (ex * G - (ex + CB) * Gp) / W
        lhs18 = (ex * F - (ex + CB) * Fp) / W
        res = (lhs17 - rhs17) ** 2 + (lhs18 - rhs18) ** 2

    d = theta - FALLBACK_K * std
    below = np.flatnonzero(xg < b)
    if len(below) >= 3:
        rb = res[below]
        rb = np.where(np.isfinite(rb), rb, np.inf)
        k = int(np.argmin(rb))
        if np.isfinite(rb[k]) and 0 < k < len(below) - 1:
            d = float(xg[below[k]])
    return float(x[-1]), float(d), b


class Strategy(BaseStrategy):
    universe = ["GLD", "SLV", "USO", "EWA", "EWC", "XLE", "XLU", "VNQ"]
    rebalance = "D"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            held = ctx.holdings.get(t, 0.0) > 0.0
            col = prices[t].iloc[-WINDOW:].to_numpy(dtype=float)
            levels = None
            if len(col) == WINDOW and np.all(np.isfinite(col)) and np.all(col > 0.0):
                levels = _levels(col)

            if levels is None:
                if held:
                    out[t] = 0.0
                    changed = True
                else:
                    out[t] = None
                continue

            x_now, d, b = levels
            if held and x_now >= b:
                out[t] = 0.0
                changed = True
            elif not held and d < b and x_now <= d:
                out[t] = SLICE
                changed = True
            else:
                out[t] = None
        return out if changed else None

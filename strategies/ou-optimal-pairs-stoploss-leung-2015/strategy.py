"""OU-optimal entry/exit pairs trading with stop-loss (GLD vs SLV).

Paper: Leung, T. and Li, X. (2015), "Optimal Mean Reversion Trading with
Transaction Costs and Stop-Loss Exit", International Journal of Theoretical
and Applied Finance 18(3), 1550020. doi:10.1142/S021902491550020X

Rules (meta.json "rules"):
1. Universe: GLD (long leg) and SLV (short leg). Rebalance daily; decisions use
   the close and trades fill at the next close.
2. Spread construction on each decision date: take the last 200 sessions of
   adjusted closes. Normalise GLD and SLV by their first close in the window
   (g_t, s_t). For each candidate hedge ratio B in {0.05, 0.10, ..., 1.00},
   define X_t = g_t - B*s_t. Fit an OU model by maximum likelihood, using the
   exact discrete AR(1) transition with dt=1/252 (regress X_t on X_{t-1}:
   slope phi, intercept, residual variance; mu=-ln(phi)/dt,
   theta=intercept/(1-phi), sigma^2 = resid_var*2*mu/(1-phi^2)). Keep the B
   with the highest average log-likelihood. Require 0<phi<1, otherwise stay flat.
3. Thresholds: with r = r_hat = 0.05 and c = c_hat = 0.001 (our trading cost, 5
   bps on each of the two legs), set the stop-loss
   L = theta - 2*sigma/sqrt(2*mu). Compute F(x) and G(x) numerically. Solve for
   the stop-loss-constrained take-profit level b_L (5.5) and the entry upper
   level d_L (5.16), using V_L from Theorem 5.1. A grid search over x on
   [L, theta+4*stationary std] maximising the respective reward ratios is
   acceptable. If L >= (mu*theta+r*c)/(mu+r) or no positive-value entry
   exists, stay flat.
4. Entry: when flat, enter if X_t (current window's normalisation) is within
   [a_L, d_L], a_L from (5.15) (a_L = L + 0.25*(d_L - L) if the solve fails).
   Entering means long spread: +1/(1+B) GLD and -B/(1+B) SLV (gross 1).
5. While in a position, freeze the entry-date values of B, L, b_L and the entry
   normalisation, and recompute X_t with them. Exit to cash when X_t >= b_L
   (take-profit) or X_t <= L (stop-loss). Otherwise no change. Long-spread only.
6. Cash earns nothing. The strategy is expected to be flat much of the time.

Implementation notes
* No state is kept between calls. The frozen entry-date values are rebuilt
  from ``prices``: the position's entry session is ``ctx.entry_date`` (the fill
  session), so the entry decision was the session before it, and the 200-row
  window ending there is re-fitted with the same deterministic code. This
  assumes the engine's one-session execution lag. lookback = 700 allows this
  for positions held up to ~500 sessions; if the entry window is no longer
  available (or cannot be rebuilt) the position is closed.
* Average log-likelihood of the Gaussian AR(1) at its MLE is
  -0.5*(ln(2*pi*v) + 1), v = mean squared residual. The best B is chosen over
  all candidates first; if its phi is not in (0, 1) the strategy stays flat.
  Ties go to the smaller B.
* F and G: with z = (x-theta)/sd (sd = sigma/sqrt(2mu)) and k = r/mu,
  F = int_0^inf u^(k-1) exp(z*u - u^2/2) du and G is the same with -z. The
  singular part is integrated exactly: U^k/k + trapezoid of
  u^(k-1)*(exp(...) - 1) on [0, U], U = max|z| + 10, 2000 points.
* Thresholds come from a 400-point grid on [L, theta+4*sd]:
  - b_L maximises the two-sided (L, b) exit value
    h(x; b) = [(b-c)(F(x)G(L)-F(L)G(x)) + (L-c)(F(b)G(x)-F(x)G(b))] /
              [F(b)G(L)-F(L)G(b)]
    at x = the first grid point above L (the optimal b does not depend on x;
    this is the value form of the smooth-fit condition (5.5)).
  - V_L(x) = h(x; b_L) on [L, b_L] and x - c above b_L (Theorem 5.1).
  - d_L maximises (V_L(x) - x - c_hat)/G(x) over points with positive value;
    a_L maximises (V_L(x) - x - c_hat)/F(x) over positive points <= d_L.
* The stop-loss and take-profit are checked on daily closes only.
* When flat with no entry signal, or if any fit/solve fails while flat, the
  strategy returns None (stays flat).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LEG = "GLD"
SHORT_LEG = "SLV"
WINDOW = 200
B_GRID = [round(0.05 * i, 2) for i in range(1, 21)]
DT = 1.0 / 252.0
R = 0.05          # r = r_hat
C = 0.001         # c = c_hat: 5 bps on each leg
STOP_SDS = 2.0
TOP_SDS = 4.0
N_X = 400
N_U = 2000
U_PAD = 10.0


def _fit_ou(win: np.ndarray) -> tuple[float, float, float, float] | None:
    """Return (B, mu, theta, sigma^2) for the best hedge ratio, or None."""
    g = win[:, 0] / win[0, 0]
    s = win[:, 1] / win[0, 1]
    best = None
    for b in B_GRID:
        x = g - b * s
        x0, x1 = x[:-1], x[1:]
        m0, m1 = x0.mean(), x1.mean()
        var0 = float(((x0 - m0) ** 2).mean())
        if not np.isfinite(var0) or var0 <= 0.0:
            continue
        phi = float(((x0 - m0) * (x1 - m1)).mean()) / var0
        icpt = float(m1 - phi * m0)
        resid = x1 - icpt - phi * x0
        v = float((resid ** 2).mean())
        if not np.isfinite(v) or v <= 0.0:
            continue
        ll = -0.5 * (math.log(2.0 * math.pi * v) + 1.0)
        if best is None or ll > best[0]:
            best = (ll, b, phi, icpt, v)
    if best is None:
        return None
    _, b, phi, icpt, v = best
    if not (0.0 < phi < 1.0):
        return None
    mu = -math.log(phi) / DT
    theta = icpt / (1.0 - phi)
    sigma2 = v * 2.0 * mu / (1.0 - phi ** 2)
    if not all(np.isfinite([mu, theta, sigma2])) or mu <= 0.0 or sigma2 <= 0.0:
        return None
    return b, mu, theta, sigma2


def _f_and_g(z: np.ndarray, k: float) -> tuple[np.ndarray, np.ndarray]:
    """F and G at standardised levels z, with exponent k = r/mu."""
    u_max = float(np.max(np.abs(z))) + U_PAD
    u = np.linspace(0.0, u_max, N_U)
    u_pow = np.zeros_like(u)
    u_pow[1:] = u[1:] ** (k - 1.0)
    base = u_max ** k / k

    def integral(a: np.ndarray) -> np.ndarray:
        body = np.expm1(np.outer(a, u) - 0.5 * u ** 2) * u_pow
        return base + np.trapezoid(body, u, axis=1)

    return integral(z), integral(-z)


def _levels(mu: float, theta: float, sigma2: float) -> tuple[float, float, float, float] | None:
    """Return (L, b_L, a_L, d_L) or None when the strategy should stay flat."""
    sd = math.sqrt(sigma2 / (2.0 * mu))
    stop = theta - STOP_SDS * sd
    if stop >= (mu * theta + R * C) / (mu + R):
        return None
    x = np.linspace(stop, theta + TOP_SDS * sd, N_X)
    f, g = _f_and_g((x - theta) / sd, R / mu)
    if not (np.all(np.isfinite(f)) and np.all(np.isfinite(g))):
        return None
    f_l, g_l = f[0], g[0]
    f0, g0 = f[1], g[1]

    # Take-profit b_L: maximise the two-sided exit value at x0 = x[1].
    bf, bg, bx = f[2:], g[2:], x[2:]
    den = bf * g_l - f_l * bg
    with np.errstate(divide="ignore", invalid="ignore"):
        h = ((bx - C) * (f0 * g_l - f_l * g0) + (stop - C) * (bf * g0 - f0 * bg)) / den
    ok = (den > 0.0) & np.isfinite(h)
    if not ok.any():
        return None
    j = int(np.argmax(np.where(ok, h, -np.inf))) + 2
    b_l = float(x[j])

    # V_L on the grid (Theorem 5.1).
    den_l = f[j] * g_l - f_l * g[j]
    v_l = ((b_l - C) * (f * g_l - f_l * g) + (stop - C) * (f[j] * g - f * g[j])) / den_l
    v_l = np.where(x <= b_l, v_l, x - C)
    net = v_l - x - C
    positive = (net > 0.0) & np.isfinite(net)
    if not positive.any():
        return None

    # Entry upper level d_L and lower level a_L.
    i_d = int(np.argmax(np.where(positive, net / g, -np.inf)))
    d_l = float(x[i_d])
    cand = positive & (x <= d_l)
    if cand.any():
        a_l = float(x[int(np.argmax(np.where(cand, net / f, -np.inf)))])
    else:
        a_l = stop + 0.25 * (d_l - stop)
    return float(stop), b_l, a_l, d_l


def _model(win: np.ndarray) -> tuple[float, float, float, float, float] | None:
    """Return (B, L, b_L, a_L, d_L) for a 200-row window, or None."""
    if win.shape[0] < WINDOW or not np.all(np.isfinite(win)) or np.any(win[0] <= 0.0):
        return None
    fit = _fit_ou(win)
    if fit is None:
        return None
    b, mu, theta, sigma2 = fit
    levels = _levels(mu, theta, sigma2)
    if levels is None:
        return None
    stop, b_l, a_l, d_l = levels
    return b, stop, b_l, a_l, d_l


class Strategy(BaseStrategy):
    universe = ["GLD", "SLV"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        data = prices[[LONG_LEG, SHORT_LEG]]
        held = [t for t in self.universe if ctx.holdings.get(t, 0.0) != 0.0]
        if held:
            return self._manage(data, ctx, held[0])
        return self._enter(data)

    def _enter(self, data: pd.DataFrame) -> dict[str, float] | None:
        if len(data) < WINDOW:
            return None
        win = data.iloc[-WINDOW:].to_numpy(dtype=float)
        model = _model(win)
        if model is None:
            return None
        b, _, _, a_l, d_l = model
        spread = win[-1, 0] / win[0, 0] - b * win[-1, 1] / win[0, 1]
        if a_l <= spread <= d_l:
            return {LONG_LEG: 1.0 / (1.0 + b), SHORT_LEG: -b / (1.0 + b)}
        return None

    def _manage(self, data: pd.DataFrame, ctx: Context, ticker: str) -> dict[str, float] | None:
        flat = {LONG_LEG: 0.0, SHORT_LEG: 0.0}
        entered = ctx.entry_date.get(ticker)
        if entered is None:
            return flat
        idx = data.index
        pos = int(idx.searchsorted(entered))
        if pos >= len(idx) or idx[pos] != entered or pos - WINDOW < 0:
            return flat
        win = data.iloc[pos - WINDOW:pos].to_numpy(dtype=float)
        model = _model(win)
        if model is None:
            return flat
        b, stop, b_l, _, _ = model
        last = data.iloc[-1].to_numpy(dtype=float)
        if not np.all(np.isfinite(last)):
            return None
        spread = last[0] / win[0, 0] - b * last[1] / win[0, 1]
        if spread >= b_l or spread <= stop:
            return flat
        return None

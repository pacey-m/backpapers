"""Hourly VAR-DCC-GARCH hedged pairs of Bitcoin, Ethereum and Litecoin.

Paper: Yousaf, I. and Ali, S. (2020), "The COVID-19 outbreak and high frequency
information transmission between major cryptocurrencies: Evidence from the
VAR-DCC-GARCH approach", Borsa Istanbul Review 20, S1-S10.
doi:10.1016/j.bir.2020.10.003

Rules (meta.json "rules"):
1. Use hourly (60-minute) bars of BTC-USD, ETH-USD and LTC-USD. Decide at every
   full hour UTC (01:00 to 23:00 and at the 24:00 close). Hourly returns are log
   changes between consecutive hourly closes.
2. Mean equation: a first-order vector autoregression of the three hourly
   returns (constant plus one lag of all three), estimated by ordinary least
   squares. Its residuals are the inputs to the volatility model.
3. Variances: for each coin a GARCH(1,1) on its residuals,
   h(t) = omega + alpha * e(t-1)^2 + beta * h(t-1), alpha and beta non-negative,
   alpha + beta below 1, by Gaussian quasi-maximum likelihood with omega set by
   variance targeting (no cross-coin spillover terms).
4. Correlations: an Engle DCC(1,1) on the standardised residuals,
   Q(t) = (1 - a - b) * S + a * z(t-1) z(t-1)' + b * Q(t-1), S the unconditional
   correlation matrix of the standardised residuals, a and b non-negative,
   a + b below 1; Q(t) rescaled to a correlation matrix. a and b are estimated
   by quasi-maximum likelihood in a second step.
5. Estimate all parameters on the 8,760 hourly observations (365 days) ending
   with the last bar of the previous UTC calendar month and keep them fixed
   during the month. Do not trade until at least 4,380 complete observations are
   available. At every hour, update the conditional variances and correlations
   with all bars completed by then, giving the covariance matrix H forecast for
   the next hour.
6. Three pairs (x, y): (BTC, ETH), (BTC, LTC), (ETH, LTC). Each is long 1 unit
   of x and short k units of y, k = H[x,y] / H[y,y], with no cap or floor.
7. Each pair gets one third of NAV as its long leg; net the legs by coin:
   BTC = 2/3, ETH = (1 - k_BTC/ETH) / 3, LTC = -(k_BTC/LTC + k_ETH/LTC) / 3.
   If the sum of absolute weights exceeds 2, scale all weights down to 2.
8. Set the positions again at every hourly decision. No return forecast, entry
   threshold, stop or volatility target; uninvested capital stays in cash.

Implementation notes
* The bars are placed on one continuous hourly grid. A return needs both
  consecutive closes. An observation is complete when the returns of all three
  coins at t and t-1 exist; other rows are skipped and the recursions carry on
  from the previous complete row.
* The estimation window is the 8,760 clock hours ending at 00:00 UTC on the
  first day of the month of the decision's session (ctx.date). The 24:00
  decision on a month's last day therefore still uses that month's parameters.
* The contract forbids state between calls, so nothing is cached: parameters are
  re-estimated at every decision. The window is the same all month, so they stay
  fixed during the month. This makes the backtest slow.
* Each likelihood is maximised deterministically: a coarse grid, then a pattern
  search with step halving. h starts at the window's residual variance and Q at
  S. With variance targeting, h = var + alpha * u(beta) and
  Q = S + a * U(b), where u and U are exponentially decayed sums.
* Returns are multiplied by 100 for numerical stability (k is unaffected).
* If the latest bar is missing for any coin, or there are too few observations,
  nothing is traded.
* lookback = 9600 hourly bars (400 days) covers the 365-day window plus the
  current month.
"""
from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_HOURS = 8760
MIN_OBS = 4380
MAX_GROSS = 2.0
MAX_PERSISTENCE = 0.9999
MAX_SEARCH_STEPS = 60
MIN_STEP = 0.001
MOVES = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]

GARCH_ALPHAS = [0.03, 0.1, 0.2, 0.35]
GARCH_BETAS = [0.3, 0.6, 0.8, 0.9, 0.95]
GARCH_STEP = 0.04
DCC_AS = [0.01, 0.03, 0.06, 0.12]
DCC_BS = [0.8, 0.9, 0.95, 0.98]
DCC_STEP = 0.016

# Unique entries of a symmetric 3x3 matrix: the diagonal, then (0,1), (0,2), (1,2).
ROWS = [0, 1, 2, 0, 0, 1]
COLS = [0, 1, 2, 1, 2, 2]


def _decay(x: np.ndarray, decay: float) -> np.ndarray:
    """y[0] = 0 and y[t] = decay * y[t-1] + x[t-1], column by column (len(x) + 1 rows)."""
    seeded = np.concatenate([np.zeros((1, x.shape[1])), x / (1.0 - decay)])
    return pd.DataFrame(seeded).ewm(alpha=1.0 - decay, adjust=False).mean().to_numpy()


def _minimise(
    loss: Callable[[float, float], float],
    firsts: list[float],
    seconds: list[float],
    step: float,
) -> tuple[float, float]:
    """Minimise loss(p, q) over p, q >= 0 and p + q <= MAX_PERSISTENCE."""
    seen: dict[tuple[float, float], float] = {}

    def score(p: float, q: float) -> float:
        if (p, q) not in seen:
            seen[(p, q)] = loss(p, q)
        return seen[(p, q)]

    best, p, q = min(
        (score(i, j), i, j) for i in firsts for j in seconds if i + j <= MAX_PERSISTENCE
    )
    for _ in range(MAX_SEARCH_STEPS):
        trials = [(round(p + i * step, 8), round(q + j * step, 8)) for i, j in MOVES]
        scored = [
            (score(i, j), i, j)
            for i, j in trials
            if i >= 0.0 and j >= 0.0 and i + j <= MAX_PERSISTENCE
        ]
        if scored and min(scored)[0] < best:
            best, p, q = min(scored)
        else:
            step /= 2.0
            if step < MIN_STEP:
                break
    return p, q


def _fit_garch(e2: np.ndarray, var: float) -> tuple[float, float]:
    """(alpha, beta) of a variance-targeted GARCH(1,1) by Gaussian QML."""
    deviation = (e2 - var)[:, None]
    filtered: dict[float, np.ndarray] = {}

    def loss(alpha: float, beta: float) -> float:
        if beta not in filtered:
            filtered[beta] = _decay(deviation, beta)[:-1, 0]
        h = var + alpha * filtered[beta]
        return float(np.sum(np.log(h) + e2 / h))

    return _minimise(loss, GARCH_ALPHAS, GARCH_BETAS, GARCH_STEP)


def _fit_dcc(outer: np.ndarray, s: np.ndarray) -> tuple[float, float]:
    """(a, b) of an Engle DCC(1,1) by the second-step Gaussian QML."""
    deviation = outer - s
    filtered: dict[float, np.ndarray] = {}
    z11, z22, z33, z12, z13, z23 = outer.T

    def loss(a: float, b: float) -> float:
        if b not in filtered:
            filtered[b] = _decay(deviation, b)[:-1]
        q = s + a * filtered[b]
        scale = np.sqrt(q[:, :3])
        r12 = q[:, 3] / (scale[:, 0] * scale[:, 1])
        r13 = q[:, 4] / (scale[:, 0] * scale[:, 2])
        r23 = q[:, 5] / (scale[:, 1] * scale[:, 2])
        det = 1.0 - r12 ** 2 - r13 ** 2 - r23 ** 2 + 2.0 * r12 * r13 * r23
        quad = (
            (1.0 - r23 ** 2) * z11
            + (1.0 - r13 ** 2) * z22
            + (1.0 - r12 ** 2) * z33
            + 2.0 * (r13 * r23 - r12) * z12
            + 2.0 * (r12 * r23 - r13) * z13
            + 2.0 * (r12 * r13 - r23) * z23
        ) / det
        return float(np.sum(np.log(det) + quad))

    return _minimise(loss, DCC_AS, DCC_BS, DCC_STEP)


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "I"
    decision_times = [f"{hour:02d}:00" for hour in range(1, 24)] + ["close"]
    bar = "60Min"
    fields = ["close"]
    lookback = 9600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[self.universe]
        index = closes.index
        if index.tz is not None:
            index = index.tz_localize(None)
        now = pd.Timestamp(ctx.time)
        if now.tz is not None:
            now = now.tz_localize(None)
        if now - index[-1] >= pd.Timedelta(minutes=30) or closes.iloc[-1].isna().any():
            return None

        # Continuous hourly grid and log returns (x100).
        one_hour = pd.Timedelta(hours=1)
        hours = np.rint(np.asarray((index - index[0]) / one_hour)).astype(np.int64)
        grid = np.full((int(hours[-1]) + 1, 3), np.nan)
        grid[hours] = closes.to_numpy(dtype=float)
        returns = 100.0 * np.diff(np.log(grid), axis=0)

        # Complete observations from the start of the estimation window to now.
        month_start = pd.Timestamp(year=ctx.date.year, month=ctx.date.month, day=1)
        window_end = int(round((month_start - index[0]) / one_hour))
        obs_hour = np.arange(2, len(grid))
        y, x = returns[1:], returns[:-1]
        use = (
            np.isfinite(y).all(axis=1)
            & np.isfinite(x).all(axis=1)
            & (obs_hour > window_end - WINDOW_HOURS)
        )
        y, x, obs_hour = y[use], x[use], obs_hour[use]
        n_win = int(np.sum(obs_hour <= window_end))
        if n_win < MIN_OBS:
            return None

        # VAR(1) by OLS on the window; residuals through the latest bar.
        design = np.column_stack([np.ones(len(x)), x])
        coef = np.linalg.lstsq(design[:n_win], y[:n_win], rcond=None)[0]
        resid = y - design @ coef

        # GARCH(1,1) per coin: parameters from the window, filter through now.
        var = np.mean(resid[:n_win] ** 2, axis=0)
        if not (var > 0.0).all():
            return None
        z = np.empty_like(resid)
        h_next = np.empty(3)
        for i in range(3):
            e2 = resid[:, i] ** 2
            alpha, beta = _fit_garch(e2[:n_win], float(var[i]))
            u = _decay((e2 - var[i])[:, None], beta)[:, 0]
            h = var[i] + alpha * u
            z[:, i] = resid[:, i] / np.sqrt(h[:-1])
            h_next[i] = h[-1]

        # DCC(1,1): S, a and b from the window, filter through now.
        s = np.corrcoef(z[:n_win].T)[ROWS, COLS]
        outer = z[:, ROWS] * z[:, COLS]
        a, b = _fit_dcc(outer[:n_win], s)
        q = s + a * _decay(outer - s, b)[-1]

        # One-step-ahead covariances and hedge ratios k = H[x,y] / H[y,y].
        r_be = q[3] / np.sqrt(q[0] * q[1])
        r_bl = q[4] / np.sqrt(q[0] * q[2])
        r_el = q[5] / np.sqrt(q[1] * q[2])
        k_be = r_be * np.sqrt(h_next[0] / h_next[1])
        k_bl = r_bl * np.sqrt(h_next[0] / h_next[2])
        k_el = r_el * np.sqrt(h_next[1] / h_next[2])

        target = np.array([2.0 / 3.0, (1.0 - k_be) / 3.0, -(k_bl + k_el) / 3.0])
        if not np.isfinite(target).all():
            return None
        gross = float(np.abs(target).sum())
        if gross > MAX_GROSS:
            target = target * ((MAX_GROSS - 1e-9) / gross)
        return {ticker: float(weight) for ticker, weight in zip(self.universe, target)}

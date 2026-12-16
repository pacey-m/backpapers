"""Rolling Johansen VECM spread trading on XLE constituents (market-neutral overlay).

Paper: Koshal, A. (2026), "Enhancing Buy-and-Hold Returns via Multivariate
Cointegration: A Daily-Rolling VECM Strategy", SSRN. doi:10.2139/ssrn.7791058

Rules (meta.json "rules"):
1. Universe: XOM, CVX, COP, EOG, SLB, PSX, MPC, VLO, OXY. Decide daily, using the
   last 250 sessions of log adjusted closes, including today.
2. Johansen test: fit a VAR in levels with 1 lag in differences (VECM k=2) and a
   restricted constant. Compute the eigenvalues and eigenvectors of the
   reduced-rank problem with numpy. Compute the trace statistics for r=0,...,8.
3. Estimated rank = the number of consecutive hypotheses, starting at r=0,
   rejected at 5%. Use these 5% trace critical values for H0 rank<=r, r=0..8:
   192.89, 156.00, 124.24, 94.15, 68.52, 47.21, 29.68, 15.41, 3.76.
4. Gate: the strategy may trade only if estimated rank >= 2. Otherwise it closes
   any open position and holds no positions (all cash).
5. Spread: take the cointegrating vector with the largest eigenvalue, beta (a
   length-9 vector). The spread series over the window is s_t = beta . log P_t.
   Compute z = (s_today - mean(s)) / std(s) over the 250-day window.
6. Entry: if flat and gate open and z > 2, go short the spread (weights = -beta).
   If z < -2, go long the spread (weights = +beta). Scale weights so that the sum
   of absolute weights is 1.0, with 0.5 long and 0.5 short in gross terms (scale
   the positive and negative parts separately to 0.5 each: dollar-neutral).
7. Exit: close all positions when z crosses back through 0, when the gate closes,
   after 20 sessions in the position, or when z moves beyond 4 in absolute value
   (stop-loss). Hold the existing weights fixed between signals ('no change').
   Do not re-estimate beta while in a position.
8. Flat in cash most of the time; the paper's buy-and-hold base layer is not
   included.

Implementation notes
* Johansen (restricted constant): Z0 = diff(log P)_t, Z1 = [log P_{t-1}, 1],
  Z2 = diff(log P)_{t-1}; R0, R1 are residuals of Z0, Z1 regressed on Z2;
  S_ij = Ri'Rj / T. The eigenproblem S11^-1 S10 S00^-1 S01 is solved in its
  symmetric form via the Cholesky factor of S11. The 9 largest eigenvalues give
  trace_r = -T * sum_{i>r} ln(1 - lambda_i). Any numerical failure closes the gate.
* beta is the first 9 entries (the price part) of the top eigenvector, normalised
  so that its largest absolute entry is +1 (this also fixes its sign). If beta
  does not have both positive and negative entries, no trade is taken.
* std(s) uses the sample standard deviation (ddof=1).
* The strategy keeps no state. While in a position, the frozen entry beta is
  recovered by re-running the Johansen fit on the 250-session window ending at
  the entry decision date, i.e. the session before ctx.entry_date (orders fill at
  the next session's close). The exit z-score uses that frozen beta with the mean
  and std of the spread over the current trailing 250-session window; the gate
  is re-tested every day on the current window.
* Direction of the open position (long or short the spread) is read from the
  sign of holdings . beta. "z crosses back through 0" means z <= 0 for a short
  spread and z >= 0 for a long spread. The time stop fires at
  sessions_held >= 20. Exits are checked on daily closes only (close-based stop).
* lookback = 300 sessions so that the 250-session entry window stays available
  for the whole holding period; if it is not, the position is closed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250
CRIT_5PCT = np.array([192.89, 156.00, 124.24, 94.15, 68.52, 47.21, 29.68, 15.41, 3.76])
MIN_RANK = 2
Z_ENTRY = 2.0
Z_STOP = 4.0
MAX_HOLD = 20
SIDE_GROSS = 0.5


def _johansen(logp: np.ndarray) -> tuple[int, np.ndarray] | None:
    """Return (estimated rank, normalised top beta) or None on numerical failure."""
    try:
        n, k = logp.shape
        dy = np.diff(logp, axis=0)
        z0 = dy[1:]
        z2 = dy[:-1]
        z1 = np.column_stack([logp[1:-1], np.ones(n - 2)])
        t = z0.shape[0]
        r0 = z0 - z2 @ np.linalg.lstsq(z2, z0, rcond=None)[0]
        r1 = z1 - z2 @ np.linalg.lstsq(z2, z1, rcond=None)[0]
        s00 = r0.T @ r0 / t
        s01 = r0.T @ r1 / t
        s11 = r1.T @ r1 / t
        chol = np.linalg.cholesky(s11)
        chol_inv = np.linalg.inv(chol)
        a = chol_inv @ s01.T @ np.linalg.solve(s00, s01) @ chol_inv.T
        a = (a + a.T) / 2.0
        vals, vecs = np.linalg.eigh(a)
        order = np.argsort(vals)[::-1]
        lam = np.clip(vals[order][:k], 0.0, 1.0 - 1e-12)
        top = chol_inv.T @ vecs[:, order[0]]
        if not (np.all(np.isfinite(lam)) and np.all(np.isfinite(top))):
            return None
        log_terms = np.log(1.0 - lam)
        rank = 0
        for r in range(k):
            trace = -t * float(log_terms[r:].sum())
            if trace > CRIT_5PCT[r]:
                rank += 1
            else:
                break
        beta = top[:k]
        pivot = beta[int(np.argmax(np.abs(beta)))]
        if pivot == 0.0 or not np.isfinite(pivot):
            return None
        return rank, beta / pivot
    except (np.linalg.LinAlgError, ValueError):
        return None


def _zscore(logp: np.ndarray, beta: np.ndarray) -> float | None:
    spread = logp @ beta
    sd = float(np.std(spread, ddof=1))
    if not np.isfinite(sd) or sd <= 0.0:
        return None
    return float((spread[-1] - spread.mean()) / sd)


class Strategy(BaseStrategy):
    universe = ["XOM", "CVX", "COP", "EOG", "SLB", "PSX", "MPC", "VLO", "OXY"]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        logp_all = np.log(prices[self.universe].to_numpy(dtype=float))
        if logp_all.shape[0] < WINDOW or not np.all(np.isfinite(logp_all[-WINDOW:])):
            return {} if ctx.holdings else None
        window = logp_all[-WINDOW:]
        today = _johansen(window)
        gate_open = today is not None and today[0] >= MIN_RANK

        if ctx.holdings:
            return self._manage(prices, ctx, logp_all, window, gate_open)

        if not gate_open:
            return None
        beta = today[1]
        z = _zscore(window, beta)
        if z is None or abs(z) <= Z_ENTRY:
            return None
        direction = -1.0 if z > Z_ENTRY else 1.0
        w = direction * beta
        pos, neg = w[w > 0].sum(), -w[w < 0].sum()
        if pos <= 0.0 or neg <= 0.0:
            return None
        out = {}
        for ticker, wi in zip(self.universe, w):
            if wi > 0:
                out[ticker] = float(SIDE_GROSS * wi / pos)
            elif wi < 0:
                out[ticker] = float(SIDE_GROSS * wi / neg)
            else:
                out[ticker] = 0.0
        return out

    def _manage(self, prices: pd.DataFrame, ctx: Context, logp_all: np.ndarray,
                window: np.ndarray, gate_open: bool) -> dict[str, float] | None:
        if not gate_open:
            return {}
        held = [t for t in self.universe if t in ctx.holdings]
        entries = [ctx.entry_date[t] for t in held if t in ctx.entry_date]
        if not entries:
            return {}
        entered = min(entries)
        if max(ctx.sessions_held(t, prices) for t in held) >= MAX_HOLD:
            return {}
        # Entry decision date = session before the fill session.
        idx = int(prices.index.searchsorted(entered)) - 1
        if idx - WINDOW + 1 < 0:
            return {}
        entry_win = logp_all[idx - WINDOW + 1: idx + 1]
        if not np.all(np.isfinite(entry_win)):
            return {}
        fit = _johansen(entry_win)
        if fit is None:
            return {}
        beta = fit[1]
        hold = np.array([float(ctx.holdings.get(t, 0.0)) for t in self.universe])
        exposure = float(hold @ beta)
        if exposure == 0.0:
            return {}
        z = _zscore(window, beta)
        if z is None or abs(z) > Z_STOP:
            return {}
        if exposure < 0.0 and z <= 0.0:   # short spread, reverted
            return {}
        if exposure > 0.0 and z >= 0.0:   # long spread, reverted
            return {}
        return None

"""Brent-WTI rolling cointegration spread mean reversion.

Paper: Buccelli, C. (2026), "Cross-Commodity Statistical Arbitrage in Crude Oil
Futures: A Rolling Cointegration and Mean-Reversion Approach", SSRN 7734860.
doi:10.2139/ssrn.7734860

Rules (meta.json "rules"):
1. Use the natural logarithms of daily adjusted closes of BNO (y) and USO (x).
2. On each session t, estimate an OLS regression y = a + b*x over the 60
   sessions ending at t-1, so that session t is not in the estimation window.
3. Compute the out-of-sample residual on t: e_t = y_t - a - b*x_t. Also compute
   the 60 in-window residuals and their standard deviation s.
4. Set z_t = (e_t - mean of the in-window residuals) / s.
5. Entry, only when flat and b > 0: if z_t > 2, the spread is rich, so short BNO
   and buy USO. If z_t < -2, buy BNO and short USO.
6. Position sizing: the BNO weight is 1/(1+b) and the USO weight is b/(1+b),
   with the signs given by the entry direction. Gross exposure is 1. Freeze b at
   its entry value and leave the weights unchanged ('no change') while the
   trade is open.
7. Exit to flat (both weights 0) when z_t crosses zero in the reverting
   direction: z_t <= 0 for a short-spread trade, or z_t >= 0 for a long-spread
   trade. z is recomputed each day with the current rolling regression.
8. Stop-loss: also exit to flat if |z_t| > 4 on the trade's side. After a stop,
   do not re-enter in the same direction until |z_t| has first fallen back
   below 2.
9. When no position is open, both weights are 0 and the capital sits in
   uninvested cash, which earns nothing.

Implementation notes
* The open trade's direction is read from ctx.holdings (BNO weight > 0 = long
  spread, < 0 = short spread). While a trade is open the strategy returns None,
  so the entry weights (and hence the entry b) stay frozen and drift with prices.
* s is the sample standard deviation (ddof=1) of the 60 in-window residuals.
  If s is zero or not finite, z is undefined and the day is skipped (None).
* Exits are evaluated before entries; there is no re-entry on an exit day.
* Signals use daily closes only, so the stop is a close-based stop.
* The post-stop block is inferred without state: an entry in a direction is
  blocked if, on some earlier session after the last session with |z| < 2, z
  was beyond 4 on that direction's side. A trade opened at |z| > 2 in that
  stretch would have been stopped there. (If the pair had been flat throughout
  because b <= 0, this blocks an entry the literal rule would allow; this is
  rare and accepted.) The search covers the z history available in the window
  (about 250 sessions).
* With fewer than 61 sessions of history the strategy stays flat.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 60
ENTRY_Z = 2.0
STOP_Z = 4.0


class Strategy(BaseStrategy):
    universe = ["BNO", "USO"]
    rebalance = "D"
    lookback = 320

    @staticmethod
    def _rolling(ly: np.ndarray, lx: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """z and b for every session j >= WINDOW, regression on rows j-60..j-1."""
        n = len(ly)
        X = np.lib.stride_tricks.sliding_window_view(lx, WINDOW)[: n - WINDOW]
        Y = np.lib.stride_tricks.sliding_window_view(ly, WINDOW)[: n - WINDOW]
        xm = X.mean(axis=1)
        ym = Y.mean(axis=1)
        dx = X - xm[:, None]
        dy = Y - ym[:, None]
        sxx = (dx * dx).sum(axis=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            b = (dx * dy).sum(axis=1) / sxx
            a = ym - b * xm
            resid = Y - a[:, None] - b[:, None] * X
            s = resid.std(axis=1, ddof=1)
            e = ly[WINDOW:] - a - b * lx[WINDOW:]
            z = (e - resid.mean(axis=1)) / s
        bad = ~np.isfinite(z) | ~np.isfinite(s) | (s <= 0.0) | ~np.isfinite(b)
        z = np.where(bad, np.nan, z)
        return z, b

    @staticmethod
    def _blocked(z_hist: np.ndarray, side: int) -> bool:
        """True if a stop on this side (side=+1: z > 4; side=-1: z < -4) occurred
        after the last session with |z| < 2."""
        calm = np.flatnonzero(np.isfinite(z_hist) & (np.abs(z_hist) < ENTRY_Z))
        seg = z_hist[calm[-1] + 1:] if len(calm) else z_hist
        seg = seg[np.isfinite(seg)]
        if side > 0:
            return bool((seg > STOP_Z).any())
        return bool((seg < -STOP_Z).any())

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        flat = {"BNO": 0.0, "USO": 0.0}
        px = prices[["BNO", "USO"]].to_numpy(dtype=float)
        if len(px) < WINDOW + 1 or not np.isfinite(px).all() or (px <= 0.0).any():
            return flat if len(px) < WINDOW + 1 else None

        ly = np.log(px[:, 0])
        lx = np.log(px[:, 1])
        z_all, b_all = self._rolling(ly, lx)
        z = float(z_all[-1])
        b = float(b_all[-1])
        if not np.isfinite(z):
            return None

        w_bno = float(ctx.holdings.get("BNO", 0.0))
        w_uso = float(ctx.holdings.get("USO", 0.0))
        if w_bno != 0.0 or w_uso != 0.0:
            # +1 = long spread (long BNO, short USO); -1 = short spread.
            direction = (1 if w_bno > 0 else -1) if w_bno != 0.0 else (1 if w_uso < 0 else -1)
            if direction < 0 and (z <= 0.0 or z > STOP_Z):
                return flat
            if direction > 0 and (z >= 0.0 or z < -STOP_Z):
                return flat
            return None

        if not np.isfinite(b) or b <= 0.0:
            return None
        z_hist = z_all[:-1]
        w_b = 1.0 / (1.0 + b)
        w_u = b / (1.0 + b)
        if z > ENTRY_Z and not self._blocked(z_hist, +1):
            return {"BNO": float(-w_b), "USO": float(w_u)}
        if z < -ENTRY_Z and not self._blocked(z_hist, -1):
            return {"BNO": float(w_b), "USO": float(-w_u)}
        return None

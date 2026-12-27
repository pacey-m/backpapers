"""Factor-conditioned robust pairs trading on four ETF pairs.

Paper: Binkert, B., Itkin, D., Mangers Bastian, P. and Teichmann, J. (2026),
"Stochastic Factors can Matter: Improving Robust Growth Under Ergodicity",
Mathematical Finance. doi:10.1111/mafi.70072

Rules (meta.json "rules"):
1. Four pairs (A, B): (EWA, EWC), (GDX, GLD), (XOP, XLE), (EWG, EWQ). The factor
   is y = natural log of the ^VIX close. ^VIX is never traded (weight 0).
2. Every session, for each pair, take the last 252 sessions up to and including
   today on which A, B and ^VIX all have a close.
3. Hedge ratio: run an ordinary least squares regression with intercept of ln(A)
   on ln(B) over that window. Call the slope beta. The spread is
   x_t = ln(A_t) - intercept - beta * ln(B_t).
4. Factor conditioning: over the same window, run a second ordinary least squares
   regression with intercept of x_t on y_t = ln(VIX_t). The conditional mean of
   the spread today is m = c + d * y_today. The conditional standard deviation s
   is the standard deviation of the residuals of this second regression.
5. Signal: z = (x_today - m) / s. The pair position is f = -z / 2, limited to the
   range from -1 to +1. A positive f means long A and short B.
6. Each pair has a gross budget of 0.5 of NAV. Weight of A = 0.5 * f / (1 + beta).
   Weight of B = -0.5 * f * beta / (1 + beta). Total gross exposure is therefore
   at most 2.
7. A pair gets zero weight if it has fewer than 252 valid sessions, if beta is
   not positive, or if s is zero or not finite.
8. Weights are recomputed and reset every session. Capital not used is left in
   cash.

Implementation notes
* Sessions where any of A, B or ^VIX is missing are dropped before taking the
  last 252. If today's row is one of them, the pair gets zero weight.
* The residual standard deviation uses ddof=0.
* lookback = 270 sessions leaves a small margin over the 252-session window for
  dropped rows.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [("EWA", "EWC"), ("GDX", "GLD"), ("XOP", "XLE"), ("EWG", "EWQ")]
FACTOR = "^VIX"
WINDOW = 252
PAIR_BUDGET = 0.5
Z_SCALE = 2.0
MAX_POSITION = 1.0


def _ols(y: np.ndarray, x: np.ndarray) -> tuple[float, float, np.ndarray]:
    """Least squares of y on x with intercept: (intercept, slope, residuals)."""
    design = np.column_stack([np.ones(len(x)), x])
    coef = np.linalg.lstsq(design, y, rcond=None)[0]
    return float(coef[0]), float(coef[1]), y - design @ coef


class Strategy(BaseStrategy):
    universe = ["EWA", "EWC", "GDX", "GLD", "XOP", "XLE", "EWG", "EWQ", "^VIX"]
    rebalance = "D"
    lookback = 270

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        for a, b in PAIRS:
            data = prices[[a, b, FACTOR]].dropna()
            if len(data) < WINDOW or data.index[-1] != prices.index[-1]:
                continue
            window = data.iloc[-WINDOW:]
            log_a = np.log(window[a].to_numpy(dtype=float))
            log_b = np.log(window[b].to_numpy(dtype=float))
            log_vix = np.log(window[FACTOR].to_numpy(dtype=float))

            # The hedge regression's residuals are the spread x_t.
            _, beta, spread = _ols(log_a, log_b)
            if not np.isfinite(beta) or beta <= 0.0:
                continue

            # x_today - (c + d * y_today) is today's residual of the second regression.
            _, _, residuals = _ols(spread, log_vix)
            s = float(np.std(residuals, ddof=0))
            if not np.isfinite(s) or s <= 0.0:
                continue

            z = float(residuals[-1]) / s
            f = float(np.clip(-z / Z_SCALE, -MAX_POSITION, MAX_POSITION))
            target[a] = PAIR_BUDGET * f / (1.0 + beta)
            target[b] = -PAIR_BUDGET * f * beta / (1.0 + beta)
        return target

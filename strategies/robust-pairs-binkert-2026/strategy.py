"""Central-tendency pairs trading with a moving mean-reversion level.

Paper: Binkert, B., Itkin, D., Mangers Bastian, P. and Teichmann, J. (2026),
"Stochastic Factors can Matter: Improving Robust Growth Under Ergodicity",
Mathematical Finance. doi:10.1111/mafi.70072 (arXiv:2512.24906)

Rules (meta.json "rules"):
1. Trade four pairs (first leg S1, second leg S2): (EWA, EWC), (EWG, EWQ),
   (XLE, XOP) and (GLD, GDX). Each pair gets one quarter of NAV as its own
   capital base.
2. Spread: on the last session of the previous calendar month, regress the
   adjusted close of S1 on that of S2 with an intercept, using the 252 sessions
   ending there. This gives the hedge ratio h and intercept m, held fixed during
   the current month. The spread on any session is X = S1 - h*S2 - m, in price
   levels. If h is zero or negative, the pair is flat.
3. Central level Y: an exponentially weighted average of X with a = 0.5/252 per
   session. Take the last 700 sessions ending on the decision date, or all
   available sessions if there are fewer. Start at Y = 0 before the first of
   them, then update Y = (1 - a)*Y + a*X on each session in order through the
   decision date, using the current month's h and m.
4. Spread variance: c = 252 times the mean of the squared daily changes of X over
   the 252-session estimation window of rule 2 (no demeaning), using that
   month's h.
5. Position in units of spread per unit of pair capital:
   theta = -(kappa / c) * (X - Y), with X and Y taken at the decision date and
   kappa = 1 per year. No entry threshold, exit rule or stop.
6. Portfolio weights for each pair: weight of S1 = 0.25 * theta * S1 close;
   weight of S2 = -0.25 * theta * h * S2 close. The rest is cash.
7. Recompute and trade every session. If the sum of absolute weights over all
   pairs exceeds 2, scale all weights by the same factor so that it equals 2.

Implementation notes
* The previous month end is the last session in the history whose calendar month
  is earlier than the decision date's month, also when the decision date is
  itself a month-end.
* The daily changes in rule 4 are those between sessions inside the estimation
  window (251 changes from 252 sessions).
* A pair uses only sessions on which both legs have prices. It is flat if it has
  fewer than 252 such sessions up to the previous month end, no price on the
  decision date, or c is zero or not finite.
* lookback = 700 sessions, the longest window used (rule 3).
* The gross cap is applied after combining all pairs. A negligible margin keeps
  floating-point rounding from pushing the scaled gross above 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [("EWA", "EWC"), ("EWG", "EWQ"), ("XLE", "XOP"), ("GLD", "GDX")]
PAIR_CAPITAL = 0.25
ESTIMATION_WINDOW = 252
LEVEL_WINDOW = 700
DECAY = 0.5 / 252.0
KAPPA = 1.0
ANNUAL_SESSIONS = 252.0
MAX_GROSS = 2.0
ROUNDING_MARGIN = 1e-12


class Strategy(BaseStrategy):
    universe = ["EWA", "EWC", "EWG", "EWQ", "XLE", "XOP", "GLD", "GDX"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}
        for first, second in PAIRS:
            legs = self._pair_weights(prices[[first, second]].dropna(), ctx.date)
            if legs is not None:
                target[first], target[second] = legs

        gross = sum(abs(w) for w in target.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross * (1.0 - ROUNDING_MARGIN)
            target = {t: w * scale for t, w in target.items()}
        return target

    def _pair_weights(
        self, pair: pd.DataFrame, date: pd.Timestamp
    ) -> tuple[float, float] | None:
        """Weights of (S1, S2) before the gross cap, or None if the pair is flat."""
        if pair.empty or pair.index[-1] != date:
            return None

        # Hedge ratio and intercept from the window ending at the previous month end.
        earlier = pair[pair.index.to_period("M") < date.to_period("M")]
        if len(earlier) < ESTIMATION_WINDOW:
            return None
        estimation = earlier.iloc[-ESTIMATION_WINDOW:]
        y_est = estimation.iloc[:, 0].to_numpy(dtype=float)
        x_est = estimation.iloc[:, 1].to_numpy(dtype=float)
        x_dev = x_est - x_est.mean()
        x_var = float(np.dot(x_dev, x_dev))
        if not x_var > 0.0:
            return None
        h = float(np.dot(x_dev, y_est - y_est.mean())) / x_var
        if not h > 0.0:
            return None
        m = float(y_est.mean() - h * x_est.mean())

        # Spread variance (annualised, not demeaned).
        changes = np.diff(y_est - h * x_est - m)
        c = ANNUAL_SESSIONS * float(np.mean(changes ** 2))
        if not (np.isfinite(c) and c > 0.0):
            return None

        # Central level: plain recursion from zero.
        window = pair.iloc[-LEVEL_WINDOW:]
        spread = window.iloc[:, 0].to_numpy(dtype=float) - h * window.iloc[:, 1].to_numpy(dtype=float) - m
        level = 0.0
        for value in spread:
            level = (1.0 - DECAY) * level + DECAY * float(value)

        theta = -(KAPPA / c) * (float(spread[-1]) - level)
        w_first = PAIR_CAPITAL * theta * float(pair.iloc[-1, 0])
        w_second = -PAIR_CAPITAL * theta * h * float(pair.iloc[-1, 1])
        if not (np.isfinite(w_first) and np.isfinite(w_second)):
            return None
        return float(w_first), float(w_second)

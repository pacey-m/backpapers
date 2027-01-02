"""Hourly Bitcoin context-mean reversion with information-ratio threshold selection.

Paper: Wołyniak, J. and Ślepaczuk, R. (2026), "From Forecast Error to Trading
Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly
Bitcoin". arXiv:2612.03609

Rules (meta.json "rules"):
1. Trade BTC-USD using 60-minute bars. Decide at the end of every UTC hour,
   every calendar day (01:00, ..., 23:00 and the 24:00 close). An order fills
   one minute after the decision.
2. Signal at each decision: take the arithmetic mean M of the last 512 hourly
   closes, including the just-completed close P, and compute the edge
   e = M / P - 1. A positive edge means the price is below its recent average.
3. A signal is allowed only if the last 512 hourly bars are consecutive calendar
   hours with none missing. Otherwise the position at that hour is zero (flat),
   both for the live position and inside the candidate histories.
4. There are 21 candidate thresholds tau, in percent: 0.125, 0.25, 0.5, 0.75, 1,
   1.5, 2, 2.5, 3, 4, 5, 7, 10, 12.5, 15, 17.5, 20, 22.5, 25, 27.5 and 30. Each
   defines a position p: +1 if e > tau, -1 if e < -tau, and 0 if |e| <= tau.
5. For each threshold keep a hypothetical account. Row s has net return
   R_s = (1 - 0.001 * |p_s - p_(s-1)|) * (1 + p_s * r_s) - 1, where r_s is the
   BTC return from the close of bar s to the close of bar s+1 and the position
   before the first row is 0. The 0.001 charge is part of the threshold score.
6. At the decision after bar b, score each threshold on at most the 8,760 most
   recent rows ending with row b-2. The row that starts at bar b-1 and the
   current row are left out. Use fewer rows when fewer are available.
7. Score = ARC / ASD, with Y = 8765.82 and n the number of rows:
   ARC = exp((Y / n) * sum of ln(1 + R_s)) - 1, and ASD = sqrt(Y) * sample
   standard deviation of R_s (denominator n - 1).
8. Cash has a score of 0. Choose the threshold with the highest score, but only
   among those with a finite, positive score. If none qualifies, choose cash.
   Also choose cash when there are fewer than 24 completed rows; a threshold
   with zero or undefined volatility cannot be chosen. If positive scores tie
   numerically, take the largest threshold.
9. Target BTC-USD weight = the position p of the chosen threshold applied to the
   current edge e (+1.0, -1.0 or 0), or 0 if cash is chosen. Flat hours leave
   the capital in cash. Trade only when the target differs from the position
   already held; otherwise make no change.

Implementation notes
* Rows exist from the first bar that has 512 bars of history. Each account is
  one continuous path: the charge on the first row of a rolling window uses the
  position of the row just before it; only the very first row ever uses 0.
* lookback = 512 + 8,760 + 2 = 9,274 bars: a full score window, the row before
  it (for its position) and the two latest bars that are not scored.
* A run of 512 bars is consecutive when its first and last timestamps are
  exactly 511 hours apart. A missing bar leaves no row; the previous row's
  return then spans the gap. If the bar ending at the decision hour is itself
  missing, the position is flat.
* "Differs from the position already held" compares the target with the sign of
  the current holding, so a position is never re-sized while its side is unchanged.
* Scores within 1e-12 of the best count as tied.
* Everything is recomputed from the window at each decision (no cache).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
CONTEXT = 512
SCORE_ROWS = 8760
MIN_ROWS = 24
COST = 0.001
HOURS_PER_YEAR = 8765.82
TIE_TOL = 1e-12
THRESHOLDS = np.array([
    0.125, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0,
    7.0, 10.0, 12.5, 15.0, 17.5, 20.0, 22.5, 25.0, 27.5, 30.0,
]) / 100.0
HOUR = pd.Timedelta(hours=1)
CONTEXT_SPAN = pd.Timedelta(hours=CONTEXT - 1)
DECISION_TIMES = [f"{hour:02d}:00" for hour in range(1, 24)] + ["close"]


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "60Min"
    lookback = CONTEXT + SCORE_ROWS + 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        held = float(np.sign(ctx.holdings.get(TICKER, 0.0)))
        target = self._target(prices[TICKER].dropna(), ctx.time)
        if target == held:
            return None
        return {TICKER: target}

    def _target(self, series: pd.Series, now: pd.Timestamp) -> float:
        """Position (+1, -1 or 0) wanted after the latest completed bar."""
        close = series.to_numpy(dtype=float)
        times = series.index
        size = len(close)
        if size < CONTEXT or now - times[-1] >= HOUR:
            return 0.0

        # edge[j] belongs to bar j + CONTEXT - 1; an incomplete context is 0 (flat).
        total = np.concatenate(([0.0], np.cumsum(close)))
        mean = (total[CONTEXT:] - total[:-CONTEXT]) / CONTEXT
        complete = np.asarray((times[CONTEXT - 1:] - times[:size - CONTEXT + 1]) == CONTEXT_SPAN)
        edge = np.where(complete, mean / close[CONTEXT - 1:] - 1.0, 0.0)

        current = float(edge[-1])
        if abs(current) <= THRESHOLDS[0]:
            return 0.0  # every threshold, and cash, is flat

        # Scored rows are edge[start:end]; the last one is bar b-2.
        end = len(edge) - 2
        count = min(SCORE_ROWS, end)
        if count < MIN_ROWS:
            return 0.0
        start = end - count

        # The edges of the scored rows, preceded by the row before (0 if there is none).
        path = edge[start - 1:end] if start > 0 else np.concatenate(([0.0], edge[:end]))
        positions = np.sign(path) * (np.abs(path) > THRESHOLDS[:, None])
        now_pos = positions[:, 1:]
        before = positions[:, :-1]

        first_bar = start + CONTEXT - 1
        end_bar = end + CONTEXT - 1
        returns = close[first_bar + 1:end_bar + 1] / close[first_bar:end_bar] - 1.0
        net = (1.0 - COST * np.abs(now_pos - before)) * (1.0 + now_pos * returns) - 1.0

        with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
            arc = np.expm1(HOURS_PER_YEAR / count * np.log1p(net).sum(axis=1))
            asd = np.sqrt(HOURS_PER_YEAR) * net.std(axis=1, ddof=1)
            score = arc / asd

        eligible = (asd > 0.0) & np.isfinite(score) & (score > 0.0)
        if not eligible.any():
            return 0.0
        best = score[eligible].max()
        chosen = np.flatnonzero(eligible & (score >= best - TIE_TOL))[-1]
        if abs(current) <= THRESHOLDS[chosen]:
            return 0.0
        return 1.0 if current > 0.0 else -1.0

"""Bitcoin context-mean reversion with information-ratio threshold selection.

Paper: Wołyniak, J. and Ślepaczuk, R. (2026), "From Forecast Error to Trading
Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly
Bitcoin". arXiv:2612.03609

Rules (meta.json "rules"):
1. Trade BTC-USD on 60-minute bars and decide once at the end of every UTC hour,
   including weekends (01:00 to 23:00 and the 24:00 close). The decision uses
   only bars completed by then, and the order fills one minute later.
2. Signal: at decision hour b, take the simple average of the last 512 hourly
   closes, including the just-completed close P_b, and compute
   e_b = average / P_b - 1.
3. For a band tau, the position is +1 (long 100% of NAV) if e_b > tau, -1 (short
   100% of NAV) if e_b < -tau, and 0 (cash) if |e_b| <= tau. The 21 bands, in
   percent, are 0.125, 0.25, 0.5, 0.75, 1, 1.5, 2, 2.5, 3, 4, 5, 7, 10, 12.5,
   15, 17.5, 20, 22.5, 25, 27.5 and 30.
4. Data eligibility: a nonzero position is allowed only if the 512 bars used are
   consecutive calendar hours with none missing. Otherwise the signal position is
   0, both for trading and in the candidate accounts.
5. Candidate accounts: for every band, keep a hypothetical account that starts
   flat. Its net return for hourly row s is
   (1 - 0.001 * |p_s - p_(s-1)|) * (1 + p_s * r_s) - 1, where p_s is the band's
   position decided at hour s and r_s = close_(s+1) / close_s - 1. The 0.001
   charge is part of the selection score.
6. Score window: at decision b, use at most the latest 8,760 candidate-return
   rows ending with row b-2. The rows for b-1 and b are excluded.
7. Score of each band over the n rows in the window:
   ARC = exp((8765.82 / n) * sum(log(1 + R_s))) - 1;
   ASD = sqrt(8765.82) * sample standard deviation of R_s (denominator n-1);
   score = ARC / ASD.
8. Selection: cash scores 0. A band can replace cash only if its score is finite
   and positive. Pick the highest such score, taking the largest band on a tie.
   Hold cash if no band qualifies, if there are fewer than 24 rows, or for any
   band whose volatility is zero or undefined.
9. Hold the position that the selected band gives for the current e_b until the
   next hourly decision; return no change if it equals the current position.

Implementation notes
* A "row" is an observed hourly bar. Across a missing hour, r_s runs to the next
  available close. The 512 bars are consecutive when they span 511 hours.
* If the bar ending at the decision hour is itself missing, there is no P_b, so
  the target is cash.
* The candidate history starts at the first complete 512-bar window. Once the
  price window is full, the history is older than the window, so all of the
  latest 8,760 rows count (ineligible ones as flat rows).
* lookback = 9,275 bars: 512 for the average, 8,760 score rows, the 2 excluded
  rows and the previous position of the first score row. It is long because the
  rules need it.
* Scores within 1e-12 of the best count as tied.
* "Equals the current position" compares direction (long, short, flat), so a
  drifted weight is not rebalanced.
* If |e_b| is within the smallest band, every band says cash, so the scores are
  not computed (same result, less work).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
MEAN_BARS = 512
BANDS = np.array([
    0.125, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0,
    7.0, 10.0, 12.5, 15.0, 17.5, 20.0, 22.5, 25.0, 27.5, 30.0,
]) / 100.0
COST = 0.001
SCORE_ROWS = 8760
EXCLUDED_ROWS = 2
MIN_ROWS = 24
HOURS_PER_YEAR = 8765.82
TIE_TOLERANCE = 1e-12
LOOKBACK = MEAN_BARS + SCORE_ROWS + EXCLUDED_ROWS + 1
DECISION_TIMES = [f"{hour:02d}:00" for hour in range(1, 24)] + ["close"]


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "I"
    lookback = LOOKBACK
    decision_times = DECISION_TIMES
    bar = "60Min"
    fields = ["close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = self._target(prices[TICKER].dropna(), ctx)
        held = ctx.holdings.get(TICKER, 0.0)
        current = float(np.sign(held))
        if target == current:
            return None
        return {TICKER: target}

    def _target(self, series: pd.Series, ctx: Context) -> float:
        """Position (+1, -1 or 0) of the selected band at this decision."""
        count = len(series)
        if count < MEAN_BARS:
            return 0.0
        # The bar ending at the decision hour must exist.
        if ctx.time is not None and ctx.time - series.index[-1] > pd.Timedelta(minutes=30):
            return 0.0

        close = series.to_numpy(dtype=float)
        elapsed = (series.index - series.index[0]) / pd.Timedelta(hours=1)
        hour = np.rint(np.asarray(elapsed, dtype=float)).astype(np.int64)

        # Signal e_s for every bar; 0 (always cash) where the window is incomplete.
        total = np.concatenate(([0.0], np.cumsum(close)))
        average = (total[MEAN_BARS:] - total[:-MEAN_BARS]) / MEAN_BARS
        complete = (hour[MEAN_BARS - 1:] - hour[:count - MEAN_BARS + 1]) == MEAN_BARS - 1
        signal = np.zeros(count)
        signal[MEAN_BARS - 1:] = np.where(complete, average / close[MEAN_BARS - 1:] - 1.0, 0.0)

        now = float(signal[-1])
        if abs(now) <= BANDS[0]:
            return 0.0

        # Score rows are [start, end): the last one is b-2.
        end = count - EXCLUDED_ROWS
        start = end - SCORE_ROWS
        if count < LOOKBACK:
            first_complete = int(np.argmax(complete)) + MEAN_BARS - 1
            start = max(start, first_complete)
        rows = end - start
        if rows < MIN_ROWS:
            return 0.0

        # Positions include row start-1, for the first row's turnover.
        window = signal[start - 1:end]
        bands = BANDS[:, None]
        position = (window > bands).astype(float) - (window < -bands).astype(float)
        held = position[:, 1:]
        previous = position[:, :-1]
        forward = close[start + 1:end + 1] / close[start:end] - 1.0
        net = (1.0 - COST * np.abs(held - previous)) * (1.0 + held * forward) - 1.0

        arc = np.exp(HOURS_PER_YEAR / rows * np.log1p(net).sum(axis=1)) - 1.0
        asd = np.sqrt(HOURS_PER_YEAR) * net.std(axis=1, ddof=1)
        score = np.zeros(len(BANDS))
        usable = np.isfinite(asd) & (asd > 0.0)
        score[usable] = arc[usable] / asd[usable]

        qualified = np.isfinite(score) & (score > 0.0)
        if not qualified.any():
            return 0.0
        best = score[qualified].max()
        tied = np.flatnonzero(qualified & (score >= best - TIE_TOLERANCE))
        tau = BANDS[tied[-1]]  # bands ascend, so the last tied one is the largest

        if now > tau:
            return 1.0
        if now < -tau:
            return -1.0
        return 0.0

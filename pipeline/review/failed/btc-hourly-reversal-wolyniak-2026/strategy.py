"""Hourly Bitcoin reversal with information-ratio threshold selection.

Paper: Wołyniak, J. and Ślepaczuk, R. (2026), "From Forecast Error to Trading
Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly
Bitcoin". arXiv:2612.03609

Rules (meta.json "rules"):
1. Trade BTC-USD on 60-minute bars. Make a decision at every UTC hour boundary
   (24 per day, including 24:00), using only bars completed by then. The order
   is filled one minute after the decision.
2. At each decision the signal is e = -(P_b / P_(b-1) - 1), where P_b is the
   close of the hourly bar just completed and P_(b-1) is the close of the bar
   one hour earlier.
3. For a threshold tau the position is +1 if e > tau, -1 if e < -tau, and 0
   otherwise. There are 21 thresholds, in percent: 0.125, 0.25, 0.5, 0.75, 1,
   1.5, 2, 2.5, 3, 4, 5, 7, 10, 12.5, 15, 17.5, 20, 22.5, 25, 27.5, 30. A
   position is not held for any fixed time and can change at every decision.
4. A nonzero signal is allowed only if the last 512 hourly bars up to and
   including bar b are consecutive calendar hours with none missing (our choice:
   hourly bar presence replaces the paper's check of 60 minute records per bar).
   Otherwise the position is 0, both live and in the candidate histories.
5. Keep a hypothetical account for each threshold. For the decision made at the
   end of bar s, its position p_s follows the rules above, and Q_s is the open
   of the hourly bar that starts at that moment (our choice, a proxy for the
   price one minute later). The account's net return is
   R_s = (1 - 0.001 * |p_s - p_(s-1)|) * (1 + p_s * (Q_(s+1) / Q_s - 1)) - 1.
   The 0.001 charge is part of the threshold score.
6. At the decision after bar b, score each threshold on its most recent R_s, at
   most 8,760 of them, ending with s = b-2. Rows b-1 and b are excluded because
   their end prices are not yet known. The history starts with decisions from
   the start of 2017, each account beginning flat (p = 0).
7. With n rows and Y = 8765.82, compute ARC = exp((Y / n) * sum(ln(1 + R_s))) - 1,
   ASD = sqrt(Y) * sample standard deviation of R_s (denominator n - 1), and the
   score ARC / ASD. Rows with a flat position count like any other, and there is
   no minimum number of trades.
8. Cash has a score of 0. A threshold replaces cash only if its score is finite
   and its ARC is positive. Take the highest score; cash wins a tie at zero, and
   among tied positive scores the largest threshold wins. Choose cash if there
   are fewer than 24 rows, and never choose a threshold whose volatility is zero
   or undefined.
9. The target BTC-USD weight is the chosen threshold's position for the current
   signal e: +1.0 (long), -1.0 (short) or 0. It is 0 when cash is chosen. The
   account is expected to be out of the market almost all the time (about 0.1%
   of hours active in the paper).

Implementation notes
* lookback = 9,300 hourly bars. The full rule needs 9,274: 8,760 scored rows,
  the two excluded rows, one earlier row for p_(s-1), and 511 bars before that
  row for its 512-bar check. This is far longer than usual for an intraday
  strategy; the engine must supply all of it, or the 8,760-row window would be
  shortened.
* Bars are labelled by their END time, so the label of bar s is its decision
  time. "From the start of 2017" means decision times at or after 2017-01-01
  00:00 UTC. Positions before that are 0, so every account begins flat.
* Q_s is the open of the next row, and Q_(s+1) of the row after it. If an hourly
  bar is missing, the next bar present stands in.
* If the bar that should have just completed is missing, the target is 0.
* The order is sent only when the sign of the target differs from the sign of
  the position held. Otherwise weights() returns None, so weight drift causes no
  trades (the paper charges only changes in the -1/0/+1 exposure).
* If |e| is not above the smallest threshold, every threshold gives position 0,
  so the scoring is skipped (same result, less work).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
THRESHOLDS = np.array(
    [0.125, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0,
     7.0, 10.0, 12.5, 15.0, 17.5, 20.0, 22.5, 25.0, 27.5, 30.0]
) / 100.0  # ascending
PRESENT_BARS = 512
MAX_ROWS = 8760
MIN_ROWS = 24
SCORE_COST = 0.001
PERIODS_PER_YEAR = 8765.82
HISTORY_START = np.datetime64("2017-01-01T00:00")
ONE_HOUR = np.timedelta64(1, "h")
LOOKBACK = 9300


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "I"
    lookback = LOOKBACK
    decision_times = [f"{hour:02d}:00" for hour in range(1, 24)] + ["close"]
    bar = "60Min"
    fields = ["open", "close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        target = self._target(prices, ctx)
        held = float(np.sign(ctx.holdings.get(TICKER, 0.0)))
        if target == held:
            return None
        return {TICKER: target}

    def _target(self, prices: pd.DataFrame, ctx: Context) -> float:
        """Target weight (-1.0, 0.0 or 1.0) at this decision."""
        bar_open = prices["open"][TICKER].to_numpy(dtype=float)
        close = prices["close"][TICKER].to_numpy(dtype=float)
        index = prices.index
        if index.tz is not None:
            index = index.tz_convert("UTC").tz_localize(None)

        present = np.isfinite(bar_open) & np.isfinite(close)
        times = index.to_numpy()[present]
        bar_open = bar_open[present]
        close = close[present]
        n = len(close)
        if n < PRESENT_BARS:
            return 0.0

        # The bar that should have just completed is missing.
        if ctx.time is not None:
            decided_at = ctx.time
            if decided_at.tzinfo is not None:
                decided_at = decided_at.tz_convert("UTC").tz_localize(None)
            if decided_at - pd.Timestamp(times[-1]) >= pd.Timedelta(hours=1):
                return 0.0

        signal = np.zeros(n)
        signal[1:] = -(close[1:] / close[:-1] - 1.0)

        # eligible[i]: the 512 bars ending at row i are consecutive hours.
        breaks = np.concatenate(([0], np.cumsum(np.diff(times) != ONE_HOUR)))
        eligible = np.zeros(n, dtype=bool)
        eligible[PRESENT_BARS - 1:] = breaks[PRESENT_BARS - 1:] == breaks[:-(PRESENT_BARS - 1)]

        current_signal = float(signal[-1])
        if not eligible[-1] or abs(current_signal) <= THRESHOLDS[0]:
            return 0.0

        # Scored rows s are start .. end-1, where end-1 = b-2.
        end = n - 2
        first_in_history = int((times < HISTORY_START).sum())
        start = max(first_in_history, end - MAX_ROWS, 1)
        if end - start < MIN_ROWS:
            return 0.0

        # Positions from row start-1 (for p_(s-1)) to row end-1.
        e = signal[start - 1:end, None]
        allowed = eligible[start - 1:end] & (times[start - 1:end] >= HISTORY_START)
        side = (e > THRESHOLDS).astype(float) - (e < -THRESHOLDS).astype(float)
        position = side * allowed[:, None]
        held = position[1:]
        previous = position[:-1]

        # Q_s = open of row s+1, Q_(s+1) = open of row s+2.
        move = bar_open[start + 2:end + 2] / bar_open[start + 1:end + 1] - 1.0
        returns = (1.0 - SCORE_COST * np.abs(held - previous)) * (1.0 + held * move[:, None]) - 1.0

        arc = np.expm1(PERIODS_PER_YEAR * np.log1p(returns).mean(axis=0))
        asd = np.sqrt(PERIODS_PER_YEAR) * returns.std(axis=0, ddof=1)
        usable = np.isfinite(arc) & np.isfinite(asd) & (arc > 0.0) & (asd > 0.0)
        if not usable.any():
            return 0.0

        score = np.full(len(THRESHOLDS), -np.inf)
        score[usable] = arc[usable] / asd[usable]
        best = score[usable].max()
        # Thresholds are ascending, so the last of the tied ones is the largest.
        chosen = THRESHOLDS[np.flatnonzero(usable & (score == best))[-1]]

        if current_signal > chosen:
            return 1.0
        if current_signal < -chosen:
            return -1.0
        return 0.0

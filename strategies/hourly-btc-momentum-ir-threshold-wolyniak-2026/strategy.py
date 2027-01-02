"""Hourly Bitcoin momentum with information-ratio threshold selection.

Paper: Wołyniak, J. and Ślepaczuk, R. (2026), "From Forecast Error to Trading
Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly
Bitcoin", arXiv:2612.03609. https://arxiv.org/abs/2612.03609

Rules (meta.json "rules"):
1. Trade BTC-USD on 60-minute bars around the clock. Decide at the end of every
   UTC hour (01:00 to 23:00 and the 24:00 close), using only completed bars;
   each order fills one minute later.
2. The signal e at each decision is the last observed hourly return: the close
   of the bar just completed divided by the close of the previous hourly bar,
   minus 1.
3. For a threshold tau, the position is +1 (long, 100% of NAV) if e > tau, -1
   (short, 100% of NAV) if e < -tau, and 0 (cash) if |e| <= tau. There is no
   fixed holding period: the position is set again at every decision.
4. The candidate thresholds are these 21 values of tau, in percent of price:
   0.125, 0.25, 0.5, 0.75, 1, 1.5, 2, 2.5, 3, 4, 5, 7, 10, 12.5, 15, 17.5, 20,
   22.5, 25, 27.5 and 30 (so 0.125 means tau = 0.00125).
5. Context filter: a nonzero position is allowed only if the latest 512 hourly
   bars, including the one just completed, all exist and are consecutive
   calendar hours (a bar counts as present whatever the number of one-minute
   records in it). Otherwise the target is 0. The same filter sets the
   candidate positions at past hours to 0.
6. For each threshold keep a hypothetical account over past hours. Its position
   p_s at hour s follows the rules above. Its return for that hour is
   R_s = (1 - 0.001 * |p_s - p_(s-1)|) * (1 + p_s * r_s) - 1. Here r_s runs from
   the execution price after hour s to the next execution price, taken as the
   open of the following hourly bar. The 0.001 is part of the authors' scoring
   of thresholds. Each account starts flat, and the history starts on
   1 January 2017.
7. At the decision after bar b, score each threshold on the most recent 8,760
   (or fewer, if fewer exist) hourly rows whose return had fully ended before
   this decision. This means rows up to s = b-2: exclude the current row b and
   row b-1.
8. Score: ARC = exp((8765.82 / n) * sum(ln(1 + R_s))) - 1;
   ASD = sqrt(8765.82) * sample standard deviation (n-1) of R_s; S = ARC / ASD,
   where n is the number of rows in the window and flat hours are included.
9. Cash has score 0. A threshold may be chosen only if its S is finite and its
   ARC is positive; take the one with the highest S. Cash wins if no threshold
   qualifies, and among thresholds with an equal positive S the largest tau
   wins.
10. Use cash if there are fewer than 24 completed rows. A threshold whose
    standard deviation is zero or undefined cannot be chosen. No minimum number
    of trades is required.
11. The target weight in BTC-USD is the position given by the chosen threshold
    applied to the current signal e, subject to the context filter; it is 0 if
    cash was chosen.

Implementation notes
* Rows are indexed by available bars. Row s has signal close[s]/close[s-1] - 1
  and return open[s+2]/open[s+1] - 1, where s+1 and s+2 are the next available
  bars. If hours are missing, the return spans the gap.
* The history that starts on 1 January 2017 is the rows whose hour lies in 2017
  or later (bar END time after 2017-01-01 00:00). Earlier bars serve only the
  512-bar filter; their candidate positions are 0, so each account starts flat.
* The switching charge of the first row in the window uses the candidate
  position of the row just before it.
* A standard deviation below 1e-15 counts as zero.
* "The bar just completed" must end less than an hour before the decision time;
  otherwise that hour is missing and the target is 0.
* When |e| is no larger than the smallest threshold, or the context filter
  fails, every choice gives 0, so the scores are not computed.
* An explicit target weight is returned at every decision.
* lookback = 9,300 bars covers 8,760 scored rows, the row before them and the
  512-bar filter.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
THRESHOLDS = np.array([
    0.125, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0,
    7.0, 10.0, 12.5, 15.0, 17.5, 20.0, 22.5, 25.0, 27.5, 30.0,
]) / 100.0
CONTEXT_BARS = 512
SCORE_ROWS = 8760
MIN_ROWS = 24
SCORING_COST = 0.001
HOURS_PER_YEAR = 8765.82
MIN_STD = 1e-15
HISTORY_START = np.datetime64("2017-01-01T00:00")


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "I"
    decision_times = [f"{hour:02d}:00" for hour in range(1, 24)] + ["close"]
    bar = "60Min"
    fields = ["open", "close"]
    lookback = 9300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {TICKER: 0.0}
        close = prices["close"][TICKER].to_numpy(dtype=float)
        opens = prices["open"][TICKER].to_numpy(dtype=float)
        present = np.flatnonzero(np.isfinite(close) & np.isfinite(opens))
        b = len(present) - 1
        if b < CONTEXT_BARS - 1:
            return flat
        # The bar just completed must exist.
        if ctx.time - prices.index[present[-1]] >= pd.Timedelta(hours=1):
            return flat

        times = prices.index.values[present]
        close = close[present]
        opens = opens[present]

        span = np.timedelta64(CONTEXT_BARS - 1, "h")
        signal_now = float(close[b] / close[b - 1] - 1.0)
        if abs(signal_now) <= THRESHOLDS[0] or times[b] - times[b - CONTEXT_BARS + 1] != span:
            return flat

        # Scored rows are lo .. b-2.
        history_first = int(np.searchsorted(times, HISTORY_START, side="right"))
        lo = max(history_first, b - 1 - SCORE_ROWS, 1)
        n = b - 1 - lo
        if n < MIN_ROWS:
            return flat

        # Past signals, set to 0 where the context filter fails or before the history.
        signal = np.zeros(b + 1)
        signal[1:] = close[1:] / close[:-1] - 1.0
        allowed = np.zeros(b + 1, dtype=bool)
        allowed[CONTEXT_BARS - 1:] = times[CONTEXT_BARS - 1:] - times[:-(CONTEXT_BARS - 1)] == span
        allowed[:history_first] = False
        signal = np.where(allowed, signal, 0.0)

        # Candidate positions for rows lo-1 .. b-2, one line per threshold.
        past = signal[lo - 1:b - 1]
        positions = np.sign(past) * (np.abs(past) > THRESHOLDS[:, None])
        held = positions[:, 1:]
        turnover = np.abs(held - positions[:, :-1])
        returns_ahead = opens[lo + 2:b + 1] / opens[lo + 1:b] - 1.0
        returns = (1.0 - SCORING_COST * turnover) * (1.0 + held * returns_ahead) - 1.0

        std = returns.std(axis=1, ddof=1)
        with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
            arc = np.expm1(HOURS_PER_YEAR / n * np.log1p(returns).sum(axis=1))
            score = arc / (np.sqrt(HOURS_PER_YEAR) * std)
        eligible = (std > MIN_STD) & np.isfinite(score) & (arc > 0.0)
        if not eligible.any():
            return flat

        ranked = np.where(eligible, score, -np.inf)
        # Reversed argmax: among equal scores the largest tau wins.
        best = len(THRESHOLDS) - 1 - int(np.argmax(ranked[::-1]))
        if abs(signal_now) <= THRESHOLDS[best]:
            return flat
        return {TICKER: 1.0 if signal_now > 0.0 else -1.0}

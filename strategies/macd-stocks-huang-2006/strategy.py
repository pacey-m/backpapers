"""Yearly re-fitted MACD long-short on individual large-cap stocks.

Paper: Huang, B. X. and Kim, Y. S. (2006), "A Test of MACD Trading Strategy",
MBA research project, Simon Fraser University.
https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/7584/etd2727.pdf

Rules (meta.json "rules"):
1. Universe: on each NYSE session, the S&P 500 members of that date. Every stock
   is handled on its own, from its own adjusted daily closes, with its own
   parameters and its own long or short state.
2. Parameters for calendar year Y are fitted once per stock, using only its
   closes on all sessions of years Y-2 and Y-1 (24 months of learning, 12 months
   of use), and stay fixed during Y. A stock without a close on every session of
   those two years has no parameters and gets zero weight. A stock that joins the
   index during Y is fitted in the same way from the same two years.
3. MACD for a triple (fast length a, slow length b, signal length s) on a window
   of closes: an EMA of length N uses alpha = 2/(N+1) and
   EMA_t = alpha*x_t + (1-alpha)*EMA_(t-1). Its first value, placed on the N-th
   observation of the window, is the weighted average of the first N observations
   with weights (1-alpha)^k, where k=0 for the newest of them and k=N-1 for the
   oldest. MACD = EMA_a(close) - EMA_b(close), defined from the b-th close.
   Signal = EMA_s of MACD, seeded in the same way on the first s MACD values.
4. Crossover signals: a buy signal occurs on day t when MACD is above Signal on t
   and was below it on t-1. A sell signal occurs when MACD is below Signal on t
   and was above it on t-1. If the two were exactly equal on t-1, compare with day
   t-2 instead. No other filter, delay, stop or profit target applies.
5. Fitting grid: every a from 1 to 29, b from a+1 to 30 and s from 2 to 10 (3,915
   triples). For each triple, MACD is computed on the two-year learning window
   alone, with the EMAs seeded at the start of that window.
6. Fit score: simulate the long-or-short rule on the learning window without
   costs. Go long at the close of the first buy signal, or short at the close of
   the first sell signal, and reverse at each opposite signal. Close the open
   position at the window's last close, ignoring any signal on that last day. The
   score is the product over all trades of (1 + d*(exit/entry - 1)), with d=+1 for
   long and -1 for short, minus 1. A triple with no trade scores 0. Choose the
   highest score; on ties, keep the first in the order a ascending, then b, then s.
7. In year Y, compute the chosen triple's MACD afresh on a series that starts
   b+s-1 sessions before the first session of Y (EMAs seeded there) and runs to
   the decision date. Each stock starts the year with no position and takes none
   until its first crossover dated on or after the first session of Y.
8. From that first crossover on, the stock's state is long after a buy signal and
   short after a sell signal, following the latest crossover. It is decided at
   each session's close.
9. At the last session of each calendar year, every position is set to zero,
   whatever the signals that day. The new year then begins flat with newly fitted
   parameters.
10. Weights: with N the number of current members that have parameters for the
    year, each long stock gets +1/N, each short stock -1/N and each stock still
    waiting for its first signal 0 (our choice). Gross exposure is therefore at
    most 1, and the net exposure follows the balance of long and short signals.

Implementation notes
* The target weights of rule 10 are returned at every session, so positions are
  reset to +-1/N daily.
* `expanding = True`: a decision late in year Y needs closes from the start of
  Y-2. `lookback = 500` is only what the first fit (on 2016-2017) needs.
* The state is rebuilt at each decision from the closes of the year (rules 7-8),
  so it does not depend on earlier calls.
* The fit is memoised on the instance, keyed by the exact bytes of the stock's
  learning-window closes. The fitted triple is a pure function of that key, so
  the memo only saves time and never changes a result.
* A close missing during year Y is skipped: the EMAs and crossovers use the
  stock's available closes, and the stock keeps its last state.
* The last session of the year is the month-end session of December.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_SLOW = 30
SIGNALS = np.arange(2, 11)
PAIRS = [(a, b) for a in range(1, MAX_SLOW) for b in range(a + 1, MAX_SLOW + 1)]
FAST = np.array([a for a, _ in PAIRS])
SLOW = np.array([b for _, b in PAIRS])
WARMUP = MAX_SLOW + int(SIGNALS[-1]) - 1   # longest b+s-1
COUNT_CAP = 40                             # beyond this every EMA uses its plain alpha
CHUNK = 50                                 # stocks fitted together


def _ema_weights() -> np.ndarray:
    """table[N, c]: weight of the c-th observation in an EMA of length N.

    For c <= N this builds the seed (the weighted average of the first c
    observations); afterwards it is alpha. c = 0 (no observation) weighs 0.
    """
    table = np.zeros((MAX_SLOW + 1, COUNT_CAP + 1))
    for length in range(1, MAX_SLOW + 1):
        alpha = 2.0 / (length + 1)
        total = np.cumsum((1.0 - alpha) ** np.arange(length))
        table[length, 1:length + 1] = 1.0 / total
        table[length, length + 1:] = alpha
    return table


EMA_WEIGHT = _ema_weights()


def _fit(closes: np.ndarray) -> list[tuple[int, int, int]]:
    """Best (a, b, s) for each column of a complete (sessions, stocks) learning window."""
    days, n = closes.shape
    lengths = np.arange(1, MAX_SLOW + 1)
    ema = np.empty((days, MAX_SLOW, n))
    level = np.zeros((MAX_SLOW, n))
    for t in range(days):
        level += EMA_WEIGHT[lengths, min(t + 1, COUNT_CAP)][:, None] * (closes[t] - level)
        ema[t] = level

    shape = (len(PAIRS), len(SIGNALS), n)
    size = len(PAIRS) * len(SIGNALS) * n
    signal = np.zeros(shape)
    last = np.full(shape, np.nan)      # MACD - Signal on t-1
    before = np.full(shape, np.nan)    # MACD - Signal on t-2
    position = np.zeros(size, dtype=np.int8)
    entry = np.ones(size)
    value = np.ones(size)

    for t in range(days - 1):          # signals on the last day are ignored
        macd = (ema[t, FAST - 1] - ema[t, SLOW - 1])[:, None, :]
        macd_count = t - SLOW[:, None] + 2
        weight = EMA_WEIGHT[SIGNALS[None, :], np.clip(macd_count, 0, COUNT_CAP)]
        signal += weight[:, :, None] * (macd - signal)
        diff = macd - signal
        if t < WARMUP:
            diff[macd_count < SIGNALS[None, :]] = np.nan
        previous = np.where(last == 0.0, before, last)
        buy = ((diff > 0.0) & (previous < 0.0)).ravel()
        sell = ((diff < 0.0) & (previous > 0.0)).ravel()
        turned = np.flatnonzero((buy & (position <= 0)) | (sell & (position >= 0)))
        price = closes[t, turned % n]
        value[turned] *= 1.0 + position[turned] * (price / entry[turned] - 1.0)
        entry[turned] = price
        position[turned] = np.where(buy[turned], 1, -1)
        before, last = last, diff

    final = closes[-1]
    score = value.reshape(-1, n) * (1.0 + position.reshape(-1, n) * (final / entry.reshape(-1, n) - 1.0)) - 1.0
    best = np.argmax(score, axis=0)    # first maximum: a, then b, then s ascending
    return [
        (int(FAST[k // len(SIGNALS)]), int(SLOW[k // len(SIGNALS)]), int(SIGNALS[k % len(SIGNALS)]))
        for k in best
    ]


def _states(closes: np.ndarray, fast_len: np.ndarray, slow_len: np.ndarray, signal_len: np.ndarray) -> np.ndarray:
    """+1, -1 or 0 per stock after the last row; row WARMUP is the first session of the year."""
    rows, n = closes.shape
    start = WARMUP - (slow_len + signal_len - 1)
    series = np.where(np.arange(rows)[:, None] >= start[None, :], closes, np.nan)

    count = np.zeros(n, dtype=int)
    fast = np.zeros(n)
    slow = np.zeros(n)
    signal = np.zeros(n)
    last = np.full(n, np.nan)
    before = np.full(n, np.nan)
    state = np.zeros(n, dtype=int)

    for i in range(rows):
        seen = np.isfinite(series[i])
        price = np.where(seen, series[i], 0.0)
        count += seen
        capped = np.minimum(count, COUNT_CAP)
        fast += np.where(seen, EMA_WEIGHT[fast_len, capped], 0.0) * (price - fast)
        slow += np.where(seen, EMA_WEIGHT[slow_len, capped], 0.0) * (price - slow)
        macd = fast - slow
        macd_count = count - slow_len + 1
        weight = EMA_WEIGHT[signal_len, np.clip(macd_count, 0, COUNT_CAP)]
        signal += np.where(seen, weight, 0.0) * (macd - signal)
        diff = np.where(macd_count >= signal_len, macd - signal, np.nan)
        if i >= WARMUP:
            previous = np.where(last == 0.0, before, last)
            state[seen & (diff > 0.0) & (previous < 0.0)] = 1
            state[seen & (diff < 0.0) & (previous > 0.0)] = -1
        before = np.where(seen, last, before)
        last = np.where(seen, diff, last)
    return state


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 500
    expanding = True

    def __init__(self) -> None:
        super().__init__()
        # Memo of a pure function: learning-window closes -> fitted (a, b, s).
        self._fits: dict[bytes, tuple[int, int, int]] = {}

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.is_month_end and ctx.date.month == 12:
            return {}

        year = ctx.date.year
        if prices.index[0] >= pd.Timestamp(year=year - 2, month=1, day=10):
            return {}   # the window does not hold all of year Y-2

        years = prices.index.year.to_numpy()
        closes = prices.to_numpy(dtype=float)
        learning = closes[(years == year - 2) | (years == year - 1)]
        columns = np.flatnonzero(np.isfinite(learning).all(axis=0))
        if len(columns) == 0:
            return {}

        keys = [learning[:, j].tobytes() for j in columns]
        missing = [(key, j) for key, j in zip(keys, columns) if key not in self._fits]
        for i in range(0, len(missing), CHUNK):
            batch = missing[i:i + CHUNK]
            fitted = _fit(learning[:, [j for _, j in batch]])
            for (key, _), triple in zip(batch, fitted):
                self._fits[key] = triple

        params = np.array([self._fits[key] for key in keys])
        first = int(np.searchsorted(years, year))
        state = _states(closes[first - WARMUP:][:, columns], params[:, 0], params[:, 1], params[:, 2])

        size = 1.0 / len(columns)
        return {prices.columns[j]: float(side) * size for j, side in zip(columns, state)}

"""MACD crossover with yearly re-fitted parameters on three US indices.

Paper: Huang, B. X. and Kim, Y. S. (2006), "A Test of MACD Trading Strategy",
https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/7584/etd2727.pdf

Rules (meta.json "rules"):
1. Three equal slices of one third of NAV: Dow Jones Industrial Average (signal
   ^DJI, traded DIA), Nasdaq Composite (signal ^IXIC, traded ONEQ) and S&P 500
   (signal ^GSPC, traded SPY). Each slice has its own parameters and signals.
2. Parameters are re-fitted once per calendar year for each index. The lengths
   (fast, slow, signal) used throughout year Y are those that scored best on all
   daily index closes of calendar years Y-2 and Y-1.
3. MACD: each EMA of length N uses a = 2/(N+1), EMA_t = a*x_t + (1-a)*EMA_(t-1).
   Its first value, dated at the N-th observation of the data segment, is the
   weighted mean of the first N observations with weights (1-a)^k (k = 0 for the
   newest). MACD line = fast EMA - slow EMA, starting where the slow EMA starts.
   Signal line = EMA of length `signal` of the MACD line, seeded the same way.
4. Buy cross on day t: MACD_t > Signal_t and either MACD was below Signal on t-1,
   or equalled it on t-1 and was below it on t-2. A sell cross is the mirror
   image. Crosses are looked for from the day after the first signal-line value.
5. Grid: fast 1..29, slow fast+1..30, signal 2..10 (3,915 combinations), each
   computed on the learning-window closes only (seeded at the window's start).
6. Score: flat at first; the first cross opens long (buy) or short (sell), every
   later opposite cross closes and reverses at that close, a cross on the
   window's last day is ignored, the open position is closed at the last close.
   Score = product over round trips of (1 + d*(exit/entry - 1)) - 1, no costs.
   Highest score wins; ties go to the first in ascending (fast, slow, signal).
   A combination with no trade scores 0.
7. In year Y the series use a segment beginning exactly slow+signal-1 sessions
   before the first session of Y, so crosses can occur from that first session.
8. In year Y each slice is flat until the first cross dated in Y, then long
   (+1/3) after a buy cross or short (-1/3) after a sell cross, until the
   opposite cross. No stop, target or filter.
9. No position carries over between years: at each new year the target comes
   only from crosses dated in the new year.
10. Decide after each close. Return new weights only when at least one slice's
    direction differs from the previous session's (or at the first decision);
    otherwise make no change. Cash is the remainder.

Implementation notes
* The index tickers are signals only and are never given a weight.
* No state is kept between calls, so each call re-fits the current year's
  parameters. They depend only on closes of years Y-2 and Y-1.
* The previous session's direction is the sign of the position in ctx.holdings:
  the order decided at t-1 has executed by the close of t. At the first decision
  nothing is held, so any non-zero target is sent.
* A slice stays in cash unless the history covers both prior calendar years in
  full (it starts no later than 4 January of year Y-2).
* expanding = True supplies the up to three calendar years a decision needs.
* Where equality on t-1 needs a t-2 value before the first signal-line value,
  there is no cross. A repeated same-direction cross changes nothing.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SLICES = (("^DJI", "DIA"), ("^IXIC", "ONEQ"), ("^GSPC", "SPY"))
SLICE = 1.0 / 3.0
MAX_SLOW = 30
LEARNING_YEARS = 2

# The parameter grid, in ascending order of (fast, slow, signal).
GRID = tuple(
    (fast, slow, signal)
    for fast in range(1, MAX_SLOW)
    for slow in range(fast + 1, MAX_SLOW + 1)
    for signal in range(2, 11)
)
FAST, SLOW, SIGNAL = (np.array(column) for column in zip(*GRID))


def _ema(x: np.ndarray, length: np.ndarray, first: np.ndarray) -> np.ndarray:
    """Column-wise EMA of ``x``; column j's data begins at row ``first[j]``."""
    alpha = 2.0 / (length + 1.0)
    keep = 1.0 - alpha
    seed_row = first + length - 1
    last_seed = int(seed_row.max())
    out = np.empty_like(x)
    ema = np.full(x.shape[1], np.nan)
    num = np.zeros(x.shape[1])
    den = np.zeros(x.shape[1])
    for t in range(x.shape[0]):
        row = x[t]
        ema = alpha * row + keep * ema
        if t <= last_seed:
            # Seed: weighted mean of the first `length` observations.
            live = (t >= first) & (t <= seed_row)
            num[live] = row[live] + keep[live] * num[live]
            den[live] = 1.0 + keep[live] * den[live]
            seeded = seed_row == t
            ema[seeded] = num[seeded] / den[seeded]
        out[t] = ema
    return out


def _macd_minus_signal(close: np.ndarray, fast: np.ndarray, slow: np.ndarray, signal: np.ndarray) -> np.ndarray:
    """MACD line minus signal line: a row per close, a column per combination."""
    lengths = np.arange(1, MAX_SLOW + 1)
    closes = np.repeat(close[:, None], MAX_SLOW, axis=1)
    ema = _ema(closes, lengths, np.zeros(MAX_SLOW, dtype=int))
    macd = np.ascontiguousarray(ema[:, fast - 1] - ema[:, slow - 1])
    return macd - _ema(macd, signal, slow - 1)


def _crosses(diff: np.ndarray) -> np.ndarray:
    """+1 on a buy cross, -1 on a sell cross, else 0 (NaN never crosses)."""
    one_back = np.full(diff.shape, np.nan)
    one_back[1:] = diff[:-1]
    two_back = np.full(diff.shape, np.nan)
    two_back[2:] = diff[:-2]
    buy = (diff > 0) & ((one_back < 0) | ((one_back == 0) & (two_back < 0)))
    sell = (diff < 0) & ((one_back > 0) | ((one_back == 0) & (two_back > 0)))
    return buy.astype(np.int8) - sell.astype(np.int8)


def _best_parameters(close: np.ndarray) -> tuple[int, int, int]:
    """The grid combination with the highest score on the learning window."""
    cross = _crosses(_macd_minus_signal(close, FAST, SLOW, SIGNAL))
    cross[-1] = 0
    by_combo = np.ascontiguousarray(cross.T)
    combo, day = np.nonzero(by_combo)  # sorted by combination, then day
    side = by_combo[combo, day]

    # A repeat of the same direction neither closes nor opens anything.
    opens = np.ones(combo.size, dtype=bool)
    opens[1:] = (combo[1:] != combo[:-1]) | (side[1:] != side[:-1])
    combo, day, side = combo[opens], day[opens], side[opens]

    # Each position exits at the next opposite cross, else at the last close.
    entry = close[day]
    exit_ = np.full(day.size, close[-1])
    same = combo[1:] == combo[:-1]
    exit_[:-1][same] = entry[1:][same]

    product = np.ones(len(GRID))
    np.multiply.at(product, combo, 1.0 + side * (exit_ / entry - 1.0))
    return GRID[int(np.argmax(product - 1.0))]


def _direction(closes: pd.Series, year: int) -> int:
    """+1, -1 or 0: the latest cross dated in ``year``, with that year's parameters."""
    if closes.empty or closes.index[0] > pd.Timestamp(year - LEARNING_YEARS, 1, 4):
        return 0
    values = closes.to_numpy(dtype=float)
    years = closes.index.year.to_numpy()
    learn_start = int(np.searchsorted(years, year - LEARNING_YEARS))
    year_start = int(np.searchsorted(years, year))
    if year_start >= values.size:
        return 0

    fast, slow, signal = _best_parameters(values[learn_start:year_start])

    segment = values[year_start - (slow + signal - 1):]
    diff = _macd_minus_signal(segment, np.array([fast]), np.array([slow]), np.array([signal]))
    cross = _crosses(diff)[:, 0]
    found = cross[cross != 0]
    return int(found[-1]) if found.size else 0


class Strategy(BaseStrategy):
    universe = ["DIA", "ONEQ", "SPY", "^DJI", "^IXIC", "^GSPC"]
    rebalance = "D"
    lookback = 505
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        year = ctx.date.year
        target = {
            traded: _direction(prices[index].dropna(), year)
            for index, traded in SLICES
        }
        if all(np.sign(ctx.holdings.get(ticker, 0.0)) == side for ticker, side in target.items()):
            return None
        return {ticker: side * SLICE for ticker, side in target.items()}

"""Walk-forward RSI and Bollinger Band dip buying on SPY.

Paper: Gundogan, D. A. (2026), "Surviving the Fee Wall: A Deflated-Sharpe,
Overfitting-Aware Benchmark of Retail Algorithmic Trading Strategies for
Sub-$5,000 Accounts", Zenodo. doi:10.5281/zenodo.21187189

Rules (meta.json "rules"):
1. Trade only SPY, long or cash, deciding on each daily close (orders fill at the
   next session's close). While in a position the weight is 1.0; otherwise 0.
2. Indicators use daily adjusted closes. RSI uses Wilder's smoothing over n
   sessions. The Bollinger middle band is the simple moving average of the last L
   closes, and the lower band is that average minus k times the standard deviation
   (population form) of the same L closes.
3. The parameters are n (integer, 2 to 30), the RSI entry threshold h (10 to 40),
   L (integer, 10 to 50) and k (1.0 to 3.0). Draw 50 candidate sets uniformly from
   these ranges with a fixed random seed of 42, and reuse the same 50 at every fit.
4. Re-fit every two months on an anchored window: all daily history from the start
   of the data through the last session before the current block. The blocks are
   Jan-Feb, Mar-Apr, May-Jun, Jul-Aug, Sep-Oct and Nov-Dec. At least 126 sessions
   of history are needed before the first fit. The chosen set is used for the
   whole block.
5. To fit, simulate the entry and exit rules for each candidate over the window,
   where a state decided at the close of day d earns SPY's return from the close of
   d+1 to the close of d+2, less 10 basis points per unit of position change. Pick
   the candidate with the highest annualised Sharpe ratio (mean over standard
   deviation of daily net returns, times sqrt(252)). Candidates that never hold a
   position are ignored.
6. Entry: when flat, go long if today's RSI(n) is below h and today's close is
   below the lower Bollinger band.
7. Exit: when long, go to cash once today's close is at or above the middle band,
   otherwise leave the position unchanged. No stop-loss or time limit. A position
   open at a re-fit is kept and judged with the new parameters.

Implementation notes
* The validator forbids np.random, so the 50 candidates come from a SplitMix64
  generator seeded with 42. Each candidate takes four draws in the order n, h, L, k.
* ``expanding = True``: ``prices`` holds all history, so the fit window is anchored
  and Wilder's smoothing starts at the first available close (an exponential mean
  with alpha = 1/n). RSI is 100 with gains and no losses, and 50 with neither.
* In the fit, every candidate starts flat and stays flat for the first 49 sessions
  (the longest warm-up). Returns are scored from the 52nd session. Candidates with
  zero return variance are ignored and ties go to the first drawn.
* Entry and exit cannot both be true on one day (the lower band is never above the
  middle band), so the simulated state is set by the latest of the two signals.
* The fit is recomputed at every decision from data before the current block, so it
  is the same throughout the block. With no usable parameters nothing is traded.
* The exit is checked on daily closes only.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
SEED = 42
N_CANDIDATES = 50
MIN_FIT_SESSIONS = 126
BLOCK_MONTHS = 2
WARMUP = 49          # sessions forced flat in the fit
FIRST_SCORED = 51    # row of the first scored return (the 52nd session)
COST = 0.001         # per unit of position change, in the fit only
ANNUALISE = 252.0


def _uniforms(count: int, seed: int) -> list[float]:
    """SplitMix64: ``count`` numbers in [0, 1) that depend only on ``seed``."""
    mask = (1 << 64) - 1
    state = seed
    out = []
    for _ in range(count):
        state = (state + 0x9E3779B97F4A7C15) & mask
        z = state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & mask
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & mask
        z = z ^ (z >> 31)
        out.append((z >> 11) / (1 << 53))
    return out


def _candidates() -> tuple[tuple[int, float, int, float], ...]:
    """The fixed (n, h, L, k) sets."""
    u = _uniforms(4 * N_CANDIDATES, SEED)
    return tuple(
        (
            2 + int(u[i] * 29),        # n: 2..30
            10.0 + 30.0 * u[i + 1],    # h: 10..40
            10 + int(u[i + 2] * 41),   # L: 10..50
            1.0 + 2.0 * u[i + 3],      # k: 1..3
        )
        for i in range(0, 4 * N_CANDIDATES, 4)
    )


CANDIDATES = _candidates()


def _rsi(close: pd.Series, n: int) -> np.ndarray:
    """Wilder's RSI from the first available close (NaN on the first row)."""
    delta = close.diff().iloc[1:]
    gain = delta.clip(lower=0.0).ewm(alpha=1.0 / n, adjust=False).mean().to_numpy()
    loss = (-delta).clip(lower=0.0).ewm(alpha=1.0 / n, adjust=False).mean().to_numpy()
    total = gain + loss
    rsi = np.full(len(close), np.nan)
    rsi[1:] = np.where(total > 0.0, 100.0 * gain / np.where(total > 0.0, total, 1.0), 50.0)
    return rsi


def _signals(close: pd.Series, n: int, h: float, length: int, k: float) -> tuple[np.ndarray, np.ndarray]:
    """Entry and exit conditions on every row of ``close``."""
    values = close.to_numpy()
    window = close.rolling(length)
    middle = window.mean().to_numpy()
    lower = middle - k * window.std(ddof=0).to_numpy()
    entry = (_rsi(close, n) < h) & (values < lower)
    leave = values >= middle
    return entry, leave


def _fit(close: pd.Series) -> tuple[int, float, int, float] | None:
    """The candidate with the best net Sharpe ratio over ``close``."""
    values = close.to_numpy()
    days = len(values)
    returns = np.zeros(days)
    returns[1:] = values[1:] / values[:-1] - 1.0
    rows = np.arange(days)

    best = None
    best_sharpe = -np.inf
    for params in CANDIDATES:
        entry, leave = _signals(close, *params)
        entry[:WARMUP] = False
        last_signal = np.maximum.accumulate(np.where(entry | leave, rows, 0))
        state = entry[last_signal].astype(float)

        held = state[FIRST_SCORED - 2:-2]
        before = state[FIRST_SCORED - 3:-3]
        net = held * returns[FIRST_SCORED:] - COST * np.abs(held - before)
        std = float(net.std())
        if std <= 0.0:
            continue
        sharpe = float(net.mean()) / std * float(np.sqrt(ANNUALISE))
        if sharpe > best_sharpe:
            best, best_sharpe = params, sharpe
    return best


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "D"
    lookback = 170  # at least 126 sessions before the current two-month block
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER]
        first_month = (ctx.date.month - 1) // BLOCK_MONTHS * BLOCK_MONTHS + 1
        block_start = pd.Timestamp(year=ctx.date.year, month=first_month, day=1)
        history = close[close.index < block_start]
        if len(history) < MIN_FIT_SESSIONS:
            return None

        params = _fit(history)
        if params is None:
            return None

        entry, leave = _signals(close, *params)
        if ctx.holdings.get(TICKER, 0.0) > 0.0:
            return {TICKER: 0.0} if leave[-1] else None
        return {TICKER: 1.0} if entry[-1] else None

"""Stock-to-Bitcoin cross-quantilogram signal.

Paper: Bouri, E. I., Sokhanvar, A., Kinateder, H. and Çiftçioğlu, S. (2025),
"Tech titans and crypto giants: Mutual returns predictability and trading
strategy implications", Journal of International Financial Markets,
Institutions and Money 99, 102109. doi:10.1016/j.intfin.2024.102109

Rules (meta.json "rules"):
1. The portfolio is either 100% long GBTC (standing in for Bitcoin), 100% short
   GBTC, or in cash. The S&P 500 index (^GSPC) is a signal only and always has
   weight 0. Decisions are made at the close of every NYSE session.
2. On each decision date t, use the latest 252 daily simple returns (one year,
   our choice) of GBTC and of ^GSPC. From each series' own 252 returns compute
   the 1/3 and 2/3 quantiles: 'middle' means between them inclusive, and 'lower
   or middle' means at or below the 2/3 quantile (tercile bands are our choice).
3. Predictability test: on the 251 pairs (GBTC return on day s+1, ^GSPC return
   on day s) in the window, compute the lag-1 cross-quantilogram: the
   correlation of the quantile hits 1[return < its alpha-quantile] minus alpha,
   with alpha = 0.5 for the stock and alpha = 0.5 or 0.1 for GBTC.
   Predictability is significant and positive if, for either GBTC alpha, the
   value is above 0 and above the 95th percentile of (bootstrap value minus
   sample value), i.e. outside a 90% band, from 1,000 stationary-bootstrap
   replicates of the pairs (quantile pairs, lag 1 and a mean block length of 6
   are our choice).
4. Expected-return filter: the expected return is the average GBTC return on day
   s+1 over the window's pairs whose day s had a middle-band ^GSPC return of the
   same sign as today's and a GBTC return at or below its 2/3 quantile (this
   estimator is our choice). A long needs it above +0.2%, a short needs it below
   -0.2%.
5. Buy (target +100% GBTC) when predictability is significant and positive,
   today's ^GSPC return is above 0 and in its middle band, today's GBTC return
   is in its lower or middle band, and the expected-return filter passes.
6. Sell short (target -100% GBTC) when predictability is significant and
   positive, today's ^GSPC return is below 0 and in its middle band, today's
   GBTC return is in its lower or middle band, and the expected-return filter
   passes.
7. Exit a long at the first session after the entry signal on which ^GSPC has a
   negative return, and a short at the first such session with a positive return
   (holding until then is our reading). If the opposite entry signal holds on
   the exit day, reverse the position; otherwise go to cash. While no exit or
   reversal applies, make no change.
8. Stop-loss and take-profit, checked on daily closes against the entry price
   (close-based checking is our choice): close a long if GBTC is 2% or more
   below entry or 5% or more above it, and a short if GBTC is 2% or more above
   entry or 5% or more below it. Do not re-enter on that same day. The strategy
   is expected to be in cash well over a third of the time.

Implementation notes
* Returns are computed on the dates where both series have a close. With fewer
  than 252 returns there are no entries.
* Stops and targets are close-based. When one fires, the position goes to cash,
  even if the opposite entry signal also holds that day (no new position).
* The position and its entry price are read from ctx. The fill session is the
  first decision date after the signal, so the ^GSPC exit check starts there.
* The bootstrap must be deterministic and np.random is not allowed, so its
  uniform draws come from a fixed splitmix64 hash of a counter. The resulting
  1,000 x 251 index matrix (circular blocks, a new block with probability 1/6)
  is the same for every decision date. Quantiles are re-estimated in each
  replicate.
* The bootstrap runs only when all the other entry conditions already hold.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "GBTC"
SIGNAL = "^GSPC"
WINDOW = 252
PAIRS = WINDOW - 1
STOCK_ALPHA = 0.5
BTC_ALPHAS = (0.5, 0.1)
REPLICATES = 1000
MEAN_BLOCK = 6
CRITICAL_LEVEL = 0.95
MIN_EXPECTED = 0.002
STOP_LOSS = 0.02
TAKE_PROFIT = 0.05


def _uniforms(count: int, offset: int) -> np.ndarray:
    """Fixed pseudo-uniform numbers in [0, 1): splitmix64 of offset+1 ... offset+count."""
    z = np.arange(offset + 1, offset + count + 1, dtype=np.uint64) * np.uint64(0x9E3779B97F4A7C15)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    z = z ^ (z >> np.uint64(31))
    return (z >> np.uint64(11)).astype(float) / 2.0 ** 53


def _bootstrap_indices() -> np.ndarray:
    """Stationary-bootstrap row indices, one replicate per row (circular blocks)."""
    size = REPLICATES * PAIRS
    shape = (REPLICATES, PAIRS)
    new_block = _uniforms(size, 0).reshape(shape) < 1.0 / MEAN_BLOCK
    new_block[:, 0] = True
    starts = (_uniforms(size, size).reshape(shape) * PAIRS).astype(int)
    position = np.arange(PAIRS)
    block_begin = np.maximum.accumulate(np.where(new_block, position, 0), axis=1)
    first_row = np.take_along_axis(starts, block_begin, axis=1)
    return (first_row + position - block_begin) % PAIRS


BOOTSTRAP = _bootstrap_indices()


def _quantilogram(x: np.ndarray, y: np.ndarray, alpha: float) -> np.ndarray:
    """Cross-quantilogram of each row: x = stock return on s, y = GBTC return on s+1."""
    hit_x = (x < np.quantile(x, STOCK_ALPHA, axis=1, keepdims=True)) - STOCK_ALPHA
    hit_y = (y < np.quantile(y, alpha, axis=1, keepdims=True)) - alpha
    scale = np.sqrt((hit_x ** 2).sum(axis=1) * (hit_y ** 2).sum(axis=1))
    return (hit_x * hit_y).sum(axis=1) / scale


def _predictable(x: np.ndarray, y: np.ndarray) -> bool:
    """True if the lag-1 dependence is significantly positive for either GBTC quantile."""
    for alpha in BTC_ALPHAS:
        sample = float(_quantilogram(x[None, :], y[None, :], alpha)[0])
        if sample <= 0.0:
            continue
        replicates = _quantilogram(x[BOOTSTRAP], y[BOOTSTRAP], alpha)
        if sample > float(np.quantile(replicates - sample, CRITICAL_LEVEL)):
            return True
    return False


def _entry_signal(btc: np.ndarray, stock: np.ndarray) -> int:
    """+1 = buy, -1 = sell short, 0 = no entry."""
    if len(stock) < WINDOW:
        return 0
    today = stock[-1]
    low, high = np.quantile(stock, [1.0 / 3.0, 2.0 / 3.0])
    btc_high = np.quantile(btc, 2.0 / 3.0)
    if today == 0.0 or not low <= today <= high or btc[-1] > btc_high:
        return 0
    side = 1 if today > 0.0 else -1
    past = stock[:-1]
    match = (past >= low) & (past <= high) & (side * past > 0.0) & (btc[:-1] <= btc_high)
    if not match.any():
        return 0
    expected = float(btc[1:][match].mean())
    if side * expected <= MIN_EXPECTED:
        return 0
    return side if _predictable(past, btc[1:]) else 0


class Strategy(BaseStrategy):
    universe = ["GBTC", "^GSPC"]
    rebalance = "D"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        data = prices[[TRADED, SIGNAL]].dropna()
        if len(data) < 2 or data.index[-1] != prices.index[-1]:
            return None
        values = data.to_numpy(dtype=float)
        returns = values[1:] / values[:-1] - 1.0
        btc = returns[-WINDOW:, 0]
        stock = returns[-WINDOW:, 1]

        position = ctx.holdings.get(TRADED, 0.0)
        if position == 0.0:
            signal = _entry_signal(btc, stock)
            return {TRADED: float(signal)} if signal else None

        side = 1 if position > 0.0 else -1
        gain = side * (values[-1, 0] / ctx.entry_price[TRADED] - 1.0)
        if gain <= -STOP_LOSS or gain >= TAKE_PROFIT:
            return {TRADED: 0.0}
        if side * stock[-1] >= 0.0:
            return None
        signal = _entry_signal(btc, stock)
        return {TRADED: float(signal) if signal == -side else 0.0}

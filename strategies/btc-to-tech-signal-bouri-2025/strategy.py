"""Bitcoin-to-tech-sector cross-quantilogram signal.

Paper: Bouri, E. I., Sokhanvar, A., Kinateder, H. and Çiftçioğlu, S. (2025),
"Tech titans and crypto giants: Mutual returns predictability and trading strategy
implications", Journal of International Financial Markets, Institutions and Money
99, 102109. doi:10.1016/j.intfin.2024.102109

Rules (meta.json "rules"):
1. Decide once a day at the close. The predictor is Bitcoin, measured by GBTC's
   simple daily close-to-close return (signal only, weight always 0). The traded
   asset is XLK, standing for the S&P 500 Information Technology sector.
2. Each day take the latest 252 sessions (one year, our choice of count). Lower
   state: a return at or below that series' rolling 10% quantile. Middle state:
   above the 10% and at or below the 90% quantile. Upper state: above the 90%
   quantile (cut-offs are our choice). Each series uses its own quantiles.
3. Compute the lag-1 cross-quantilogram over the latest 252 pairs (XLK return on
   day s, GBTC return on day s-1). Each return is turned into a quantile hit, 1 if
   below its sample quantile else 0, minus the quantile level. The statistic is the
   sum of the products of the two hit series divided by the square root of the
   product of their sums of squares. Use GBTC level 0.5 with XLK level 0.1, and
   GBTC level 0.5 with XLK level 0.5 (pairs are our choice).
4. Significant positive predictability exists if, for at least one of the two
   pairs, the statistic is above zero and above the 95th percentile of (bootstrap
   statistic minus sample statistic). This is a 90% interval from 1,000
   stationary-bootstrap replicates of the paired observations, with mean block
   length 10 sessions (block length and fixed random seed are our choice).
5. Cost filter: the expected return is the mean XLK return on the following day
   over those of the 252 pairs whose earlier day had a GBTC return of the same sign
   as today's, GBTC in the middle state and XLK at or below its 90% quantile (this
   definition is our choice). A buy needs this mean above +0.2%; a sell needs it
   below -0.2%.
6. Buy signal: predictability is significant, GBTC rose today, today's GBTC return
   is in the middle state, today's XLK return is in the lower or middle state, and
   the cost filter passes. Target XLK weight +1.0.
7. Sell signal: predictability is significant, GBTC fell today, today's GBTC return
   is in the middle state, today's XLK return is in the lower or middle state, and
   the cost filter passes. Target XLK weight -1.0.
8. Predictor exit: close a long on the first day after the signal day on which
   GBTC's daily return is negative. Close a short on the first such day on which it
   is positive (checking every later day is our choice). If the opposite entry
   signal holds on that day, reverse the position instead of going to cash.
9. Stop-loss and take-profit, checked on daily closes (our choice): close a long if
   XLK is 2% or more below its entry price or 5% or more above it. Close a short if
   XLK is 2% or more above its entry price or 5% or more below it.
10. The whole portfolio is in XLK when a position is open (100% long or 100%
    short). With no position and no signal it stays in cash. With a position and no
    exit or opposite signal, make no change. The rule is expected to be in cash
    most of the time.

Implementation notes
* lookback = 254 closes give 253 returns: 252 pairs plus the one-session lag.
  With less history nothing is done.
* Today's 10% and 90% cut-offs (latest 252 returns, today included, linear
  interpolation) are also used to classify the earlier days in the cost filter.
  All three conditions of rule 5 refer to the earlier day s-1; the return averaged
  is XLK's on day s. With no qualifying pair there is no trade.
* The bootstrap resamples (XLK s, GBTC s-1) pairs jointly and recomputes the
  quantiles in every replicate. The engine forbids np.random, so the fixed-seed
  uniforms come from a SplitMix64 generator, which is fully deterministic.
* The stop and target are close-based: they are checked on daily closes only.
* A stop or target with a same-direction signal on the same day goes to cash.
* A GBTC return of exactly zero triggers neither an entry nor a predictor exit.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = "XLK"
PREDICTOR = "GBTC"
WINDOW = 252
LOW_STATE = 0.10
HIGH_STATE = 0.90
PREDICTOR_LEVEL = 0.5
TRADED_LEVELS = (0.1, 0.5)
REPLICATES = 1000
MEAN_BLOCK = 10
SEED = 20250101
CRITICAL_PERCENTILE = 0.95
COST_HURDLE = 0.002
STOP_LOSS = 0.02
TAKE_PROFIT = 0.05


def _uniforms(count: int) -> np.ndarray:
    """``count`` uniforms on [0, 1) from SplitMix64 with the fixed seed."""
    z = np.arange(1, count + 1, dtype=np.uint64) * np.uint64(0x9E3779B97F4A7C15) + np.uint64(SEED)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    z = z ^ (z >> np.uint64(31))
    return (z >> np.uint64(11)).astype(np.float64) / 2.0 ** 53


def _bootstrap_indices(n: int) -> np.ndarray:
    """Stationary-bootstrap row indices, shape (REPLICATES, n), wrapping around."""
    draws = _uniforms(2 * REPLICATES * n).reshape(2, REPLICATES, n)
    new_block = draws[0] < 1.0 / MEAN_BLOCK
    new_block[:, 0] = True
    starts = (draws[1] * n).astype(np.int64)
    position = np.arange(n)
    block_begin = np.maximum.accumulate(np.where(new_block, position, 0), axis=1)
    first = np.take_along_axis(starts, block_begin, axis=1)
    return (first + position - block_begin) % n


def _cross_quantilogram(x: np.ndarray, z: np.ndarray, x_level: float, z_level: float) -> np.ndarray:
    """Cross-quantilogram along the last axis (0 where the denominator is zero)."""
    psi_x = (x < np.quantile(x, x_level, axis=-1, keepdims=True)) - x_level
    psi_z = (z < np.quantile(z, z_level, axis=-1, keepdims=True)) - z_level
    top = (psi_x * psi_z).sum(axis=-1)
    bottom = np.sqrt((psi_x ** 2).sum(axis=-1) * (psi_z ** 2).sum(axis=-1))
    return np.divide(top, bottom, out=np.zeros_like(top), where=bottom > 0.0)


def _predictable(x: np.ndarray, z: np.ndarray) -> bool:
    """Significant positive lag-1 predictability for at least one quantile pair."""
    indices = None
    for level in TRADED_LEVELS:
        sample = float(_cross_quantilogram(x, z, level, PREDICTOR_LEVEL))
        if sample <= 0.0:
            continue
        if indices is None:
            indices = _bootstrap_indices(len(x))
        replicates = _cross_quantilogram(x[indices], z[indices], level, PREDICTOR_LEVEL)
        if sample > float(np.quantile(replicates - sample, CRITICAL_PERCENTILE)):
            return True
    return False


def _entry_signal(traded: np.ndarray, predictor: np.ndarray) -> int:
    """+1 buy, -1 sell, 0 none, from the latest WINDOW + 1 daily returns."""
    today = float(predictor[-1])
    direction = int(np.sign(today))
    if direction == 0:
        return 0

    traded_high = np.quantile(traded[1:], HIGH_STATE)
    predictor_low, predictor_high = np.quantile(predictor[1:], [LOW_STATE, HIGH_STATE])
    if not (predictor_low < today <= predictor_high and traded[-1] <= traded_high):
        return 0

    following = traded[1:]      # XLK on day s
    earlier = predictor[:-1]    # GBTC on day s-1
    similar = (
        (np.sign(earlier) == direction)
        & (earlier > predictor_low)
        & (earlier <= predictor_high)
        & (traded[:-1] <= traded_high)
    )
    if not similar.any():
        return 0
    expected = float(following[similar].mean())
    if direction * expected <= COST_HURDLE:
        return 0

    return direction if _predictable(following, earlier) else 0


class Strategy(BaseStrategy):
    universe = ["XLK", "GBTC"]
    rebalance = "D"
    lookback = WINDOW + 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[[TRADED, PREDICTOR]].to_numpy(dtype=float)[-(WINDOW + 2):]
        if len(closes) < WINDOW + 2 or not np.isfinite(closes).all() or (closes <= 0.0).any():
            return None
        returns = closes[1:] / closes[:-1] - 1.0
        traded, predictor = returns[:, 0], returns[:, 1]

        held = int(np.sign(ctx.holdings.get(TRADED, 0.0)))
        if held != 0:
            change = float(closes[-1, 0]) / ctx.entry_price[TRADED] - 1.0
            gain = held * change
            predictor_turned = held * float(predictor[-1]) < 0.0
            if not (predictor_turned or gain <= -STOP_LOSS or gain >= TAKE_PROFIT):
                return None

        signal = _entry_signal(traded, predictor)
        if held == 0:
            if signal == 0:
                return None
            return {TRADED: float(signal), PREDICTOR: 0.0}

        target = float(signal) if signal == -held else 0.0
        return {TRADED: target, PREDICTOR: 0.0}

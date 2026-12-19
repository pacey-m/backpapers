"""MACD signal-line long-short on multi-asset futures.

Paper: Tharavanij, P., Siraprapasiri, V. and Rajchamaha, K. (2015),
"Performance of technical trading rules: evidence from Southeast Asian stock
markets", SpringerPlus 4:552. doi:10.1186/s40064-015-1334-7

Rules (meta.json "rules"):
1. Universe: ES=F, ZN=F, CL=F, GC=F, ZC=F, 6E=F, 6J=F. Rebalance daily.
2. For each future, build a price series from its back-adjusted closes.
   Back-adjusted prices can be non-positive or hard to use as levels, so
   compute MACD on the cumulative-return index instead: index_t = product of
   (1 + daily return) from the start of the available history, scaled to
   start at 100.
3. Compute EMA(12) and EMA(26) of that index, with alpha = 2/(N+1), seeded
   with the simple average of the first N values. MACD = EMA12 - EMA26.
   Signal = EMA(MACD, 9), seeded the same way.
4. State per future: long if MACD > signal, short if MACD < signal. The state
   persists until the opposite crossover (so the position is always long or
   short once the indicators are warmed up). If MACD equals signal exactly,
   keep the previous state.
5. Weights: each of the 7 futures gets +1/7 if long and -1/7 if short, so
   gross exposure is 1.0 and the sum of absolute weights stays below 2.
6. Signals use the close of day t, and execution happens at the next
   session's close under the engine's standard timing. Use all available
   history (up to about 700 sessions) for the EMA warm-up.
7. The strategy is always long or short, with no cash slice.

Implementation notes
* "All available history" is the engine's window of lookback = 700 sessions;
  the cumulative-return index and the EMA seeds start at the first priced row
  of that window, so the full MACD/signal series is recomputed on every call
  (deterministic, no state kept on self).
* Daily return = ratio of consecutive adjusted closes minus 1. A non-finite
  return (e.g. a zero back-adjusted price) is treated as 0 (index unchanged).
* The state is found by walking the MACD - signal series from its first valid
  value: > 0 sets long, < 0 sets short, exactly 0 keeps the previous state.
* A future whose latest close is missing, or with too little history to have
  a warmed-up signal line (26 + 9 - 1 = 34 observations), gets weight 0.
* "Rebalance daily": the full target weights (+/-1/7) are returned every
  session, so drift is reset to equal weights each day.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FAST = 12
SLOW = 26
SIGNAL = 9
UNIVERSE = ["ES=F", "ZN=F", "CL=F", "GC=F", "ZC=F", "6E=F", "6J=F"]
WEIGHT = 1.0 / len(UNIVERSE)


def _ema(x: np.ndarray, n: int) -> np.ndarray:
    """EMA with alpha = 2/(n+1), seeded with the mean of the first n values."""
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    alpha = 2.0 / (n + 1.0)
    out[n - 1] = float(np.mean(x[:n]))
    for i in range(n, len(x)):
        out[i] = alpha * x[i] + (1.0 - alpha) * out[i - 1]
    return out


def _state(series: pd.Series) -> int:
    """+1 long, -1 short, 0 not warmed up."""
    p = series.dropna().to_numpy(dtype=float)
    if len(p) < SLOW + SIGNAL - 1:
        return 0
    ret = np.zeros(len(p))
    with np.errstate(divide="ignore", invalid="ignore"):
        ret[1:] = p[1:] / p[:-1] - 1.0
    ret[~np.isfinite(ret)] = 0.0
    index = 100.0 * np.cumprod(1.0 + ret)

    macd = _ema(index, FAST) - _ema(index, SLOW)
    start = SLOW - 1
    signal = np.full(len(macd), np.nan)
    signal[start:] = _ema(macd[start:], SIGNAL)
    diff = macd - signal

    state = 0
    for d in diff[start + SIGNAL - 1:]:
        if not np.isfinite(d):
            continue
        if d > 0.0:
            state = 1
        elif d < 0.0:
            state = -1
    return state


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns or not np.isfinite(prices[t].iloc[-1]):
                out[t] = 0.0
                continue
            out[t] = float(_state(prices[t]) * WEIGHT)
        return out

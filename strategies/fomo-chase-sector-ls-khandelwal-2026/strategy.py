"""FOMO chasing with a euphoria filter on sector ETFs (long-short).

Paper: Khandelwal, A. (2026), "The FOMO Cycle: How Fear of Missing Out
Influences Financial Markets", Journal of Multidisciplinary Knowledge.
doi:10.36676/jmk.v6.i2.211

Rules (meta.json "rules"):
1. At each month-end, compute for each of the 9 ETFs the 126-session return
   of adjusted closes.
2. Compute the stretch z-score = (close - 50-session simple moving average) /
   (standard deviation of the last 50 closes).
3. Euphoria filter: an ETF with z > 2 is not eligible for the long side.
4. Long side: among eligible ETFs, take the 3 with the highest 126-session
   return. Give each weight +1/6.
5. Short side: the 3 ETFs with the lowest 126-session return get weight -1/6
   each. Shorts have no filter.
6. If fewer than 3 ETFs are eligible for the long side, hold only the eligible
   ones at +1/6 each. The rest of the capital stays in cash.
7. Weights are held until the next month-end. Gross exposure is at most 1.

Implementation notes
* 126-session return = close[t] / close[t-126] - 1 (needs 127 rows).
* The standard deviation uses ddof=0 over the last 50 closes, the same window
  as the SMA. If it is 0, z is treated as 0.
* An ETF without enough history (or with a NaN signal) is skipped on both sides.
* Ties are broken by ticker name, so the result is deterministic.
* Long and short sides are chosen independently, as the rules say. If an ETF
  lands in both (possible only when the filter removes most strong sectors),
  its +1/6 and -1/6 add up to 0. Gross exposure stays at most 1.
* The engine's forced first decision is not a month-end; the latest close is
  used there like on any other decision date.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RET_WINDOW = 126
Z_WINDOW = 50
Z_MAX = 2.0
N_LONG = 3
N_SHORT = 3
LEG_WEIGHT = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "M"
    lookback = 150

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        rets: dict[str, float] = {}
        zs: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                continue
            s = prices[t].dropna()
            if len(s) < RET_WINDOW + 1:
                continue
            close = float(s.iloc[-1])
            past = float(s.iloc[-(RET_WINDOW + 1)])
            if not (math.isfinite(close) and math.isfinite(past)) or past <= 0.0:
                continue
            last = s.iloc[-Z_WINDOW:]
            sma = float(last.mean())
            sd = float(last.std(ddof=0))
            z = 0.0 if (not math.isfinite(sd) or sd == 0.0) else (close - sma) / sd
            if not math.isfinite(z):
                continue
            rets[t] = close / past - 1.0
            zs[t] = z

        out = {t: 0.0 for t in self.universe}

        eligible = [t for t in rets if zs[t] <= Z_MAX]
        longs = sorted(eligible, key=lambda t: (-rets[t], t))[:N_LONG]
        shorts = sorted(rets, key=lambda t: (rets[t], t))[:N_SHORT]

        for t in longs:
            out[t] += LEG_WEIGHT
        for t in shorts:
            out[t] -= LEG_WEIGHT
        return {t: float(w) for t, w in out.items()}

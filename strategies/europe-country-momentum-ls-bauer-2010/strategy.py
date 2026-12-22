"""European country ETF momentum, long-short.

Paper: Bauer, R. M. M. J., Cosemans, M. and Schotman, P. C. (2010),
"Conditional Asset Pricing and Stock Market Anomalies in Europe",
European Financial Management. doi:10.1111/j.1468-036x.2008.00453.x

Rules (meta.json "rules"):
1. At each month-end, compute for each ETF the return from the close 12 months
   earlier (about 252 sessions back) to the close about 1 month earlier (about
   21 sessions back). This is the 12-1 momentum signal and skips the latest
   month.
2. Rank the 10 ETFs by this signal.
3. Go long the top 3 ETFs at +1/3 each (total +1.0) and short the bottom 3 at
   -1/3 each (total -1.0). Hold the other 4 at zero.
4. Rebalance monthly. Gross exposure is 2.0 and net exposure is 0.

Implementation notes
* The signal uses session offsets, as the rules and the extraction notes give
  them: signal = close[t-21] / close[t-252] - 1, where t is the decision date
  (the month-end; for the engine's one forced initial decision, the latest
  session). This needs 253 rows, so lookback = 260.
* An ETF with a missing, zero or non-finite price at either point has no
  signal. Following the extraction notes, if fewer than 6 ETFs have a valid
  signal, the strategy holds nothing (cannot form a 3-long/3-short book).
* Ties in the ranking are broken deterministically by ticker name.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LAG = 252
SKIP_LAG = 21
N_SIDE = 3
SIDE_WEIGHT = 1.0 / N_SIDE


class Strategy(BaseStrategy):
    universe = ["EWG", "EWU", "EWQ", "EWI", "EWP", "EWN", "EWL", "EWD", "EWK", "EWO"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LONG_LAG + 1:
            return {}
        recent = prices.iloc[-1 - SKIP_LAG]
        past = prices.iloc[-1 - LONG_LAG]

        signals: list[tuple[float, str]] = []
        for t in self.universe:
            p0 = float(past[t]) if t in past.index else float("nan")
            p1 = float(recent[t]) if t in recent.index else float("nan")
            if not (math.isfinite(p0) and math.isfinite(p1)) or p0 <= 0.0:
                continue
            signals.append((p1 / p0 - 1.0, t))

        if len(signals) < 2 * N_SIDE:
            return {}

        ranked = sorted(signals, key=lambda x: (-x[0], x[1]))
        longs = [t for _, t in ranked[:N_SIDE]]
        shorts = [t for _, t in ranked[-N_SIDE:]]

        out: dict[str, float] = {t: 0.0 for t in self.universe}
        for t in longs:
            out[t] = SIDE_WEIGHT
        for t in shorts:
            out[t] = -SIDE_WEIGHT
        return out

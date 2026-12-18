"""Equal-weight SRI basket held in elevated geopolitical-stress regimes.

Paper: Aslam, A. and Newaz, M. K. (2026), "Socially Responsible Investment
Indices and Geopolitical Risk: Quantile Time-Frequency Connectedness and
Conditional Performance", Business Strategy and the Environment.
doi:10.1002/bse.71924

Rules (meta.json "rules"):
1. Stress proxy: the 10-session average of the ^VIX close, ranked as a
   percentile against its own previous 500 sessions of 10-session averages
   (use all available history if fewer than 500 sessions, minimum 250).
2. Decide each session close. Enter the basket when the percentile is at or
   above 0.75 (elevated regime). Stay in until the percentile falls below
   0.50, then exit to cash. Hold the position unchanged in between.
3. When in the basket, hold ICLN, PBW and SUSA at 1/3 each (total weight 1).
   Otherwise all weights are 0 and the capital stays in cash (no interest).
4. ^VIX is a signal only and always has weight 0.
5. Expected to be out of the market a majority of the time (roughly 60-70%).

Implementation notes
* Percentile = fraction of the previous (up to 500) 10-session VIX averages
  that are <= the current 10-session average. The current value is not part
  of its own comparison set.
* lookback = 510 rows: 9 rows warm up the first average, leaving 501
  averages (500 previous plus the current one).
* The in/out state is read from ctx.holdings (in = any basket ETF held);
  the initial state is out. Between the thresholds, or when fewer than 250
  previous averages exist, the strategy returns None (no change), so the
  position is not rebalanced daily and drifts with prices.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^VIX"
BASKET = ["ICLN", "PBW", "SUSA"]
AVG_WINDOW = 10
RANK_WINDOW = 500
MIN_HISTORY = 250
ENTRY_PCT = 0.75
EXIT_PCT = 0.50


class Strategy(BaseStrategy):
    universe = ["^VIX", "ICLN", "PBW", "SUSA"]
    rebalance = "D"
    lookback = 510

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        vix = prices[SIGNAL].dropna()
        avg = vix.rolling(AVG_WINDOW).mean().dropna()
        if len(avg) < MIN_HISTORY + 1:
            return None
        current = float(avg.iloc[-1])
        previous = avg.iloc[:-1].iloc[-RANK_WINDOW:]
        pct = float((previous <= current).mean())

        in_basket = any(ctx.holdings.get(t, 0.0) != 0.0 for t in BASKET)
        if not in_basket and pct >= ENTRY_PCT:
            out = {t: 1.0 / len(BASKET) for t in BASKET}
            out[SIGNAL] = 0.0
            return out
        if in_basket and pct < EXIT_PCT:
            return {t: 0.0 for t in self.universe}
        return None

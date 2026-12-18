"""Long-term reversal in country equity ETFs.

Paper: Zaremba, A., Kizys, R. and Raza, M. W. (2019), "The Long-Run Reversal
in the Long Run: Insights from Two Centuries of International Equity Returns",
Journal of Empirical Finance. doi:10.1016/j.jempfin.2019.11.007

Rules (meta.json "rules"):
1. Universe: the 19 country ETFs plus SPY (20 instruments, all treated as
   country equity markets).
2. At each month-end, compute each ETF's return over the past 60 months,
   skipping the most recent 12 months (return from the close 60 months ago to
   the close 12 months ago). With months of 21 sessions: lookback return =
   close[t-252] / close[t-1260] - 1, capped at the available history. If fewer
   than 1260 sessions are available, use the return from the earliest close
   available to close[t-252].
3. Rank the ETFs with a valid signal. Long the bottom third (lowest past
   return) with equal weights summing to +0.5, and short the top third
   (highest past return) with equal weights summing to -0.5.
4. Other ETFs get weight 0. Gross exposure is 1. Rebalance monthly, holding
   until the next month-end.

Implementation notes
* The rule text is garbled about the history needed. It says "at least 36
  months", which is about 756 sessions, but the engine provides only about 700
  sessions. We follow the extraction notes instead: lookback = 700 sessions,
  the signal runs from the oldest close in the window to the close 252
  sessions before t, and an ETF needs at least 600 priced sessions to get a
  signal. ETFs without that history are left out of the ranking.
* "Close 252 sessions before t" is prices.iloc[-253], because the last row is t.
* Each side holds floor(n / 3) ETFs, where n is the number of valid signals
  (6 a side with all 20). If n < 3, the strategy holds nothing.
* Ties in the signal are broken by ticker in alphabetical order, the same way
  on both sides.
* The engine's forced first decision is not a month-end. The same rule is
  applied there to the latest close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK = 700
SKIP = 252
MIN_HISTORY = 600
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWG", "EWU", "EWC", "EWA", "EWH", "EWS", "EWP", "EWI", "EWQ",
        "EWN", "EWD", "EWL", "EWK", "EWW", "EWZ", "EWY", "EWT", "EZA", "SPY",
    ]
    rebalance = "M"
    lookback = LOOKBACK

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MIN_HISTORY or len(prices) <= SKIP:
            return {}
        signals: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                continue
            col = prices[t]
            valid = col.dropna()
            if len(valid) < MIN_HISTORY:
                continue
            start = float(valid.iloc[0])
            end = float(col.iloc[-(SKIP + 1)])
            if not (math.isfinite(start) and math.isfinite(end)) or start <= 0.0:
                continue
            signals[t] = end / start - 1.0

        k = len(signals) // 3
        if k == 0:
            return {}
        losers = sorted(signals, key=lambda t: (signals[t], t))[:k]
        winners = sorted(signals, key=lambda t: (-signals[t], t))[:k]

        out = {t: 0.0 for t in self.universe}
        for t in losers:
            out[t] = SIDE_GROSS / k
        for t in winners:
            out[t] = -SIDE_GROSS / k
        return out

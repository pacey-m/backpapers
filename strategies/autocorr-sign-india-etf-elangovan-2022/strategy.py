"""Daily return-sign rule on Indian equities (autocorrelation exploit).

Paper: Elangovan, R., Gnanasekar, I. F. and Parayitam, S. (2022), "Testing the
market efficiency in Indian stock market: evidence from Bombay Stock Exchange
broad market indices", Journal of Economics Finance and Administrative Science.
doi:10.1108/jefas-04-2021-0040

Rules (meta.json "rules"):
1. Decision on each session close for INDA (daily rebalance); trades fill at
   the next session's close.
2. Compute r = INDA's close-to-close return of the latest session.
3. If r > 0, the target weight is +1.0 (fully long). If r < 0, the target
   weight is -1.0 (short). If r == 0, keep the previous weight.
4. No leverage beyond 1x gross; the strategy is never in cash apart from the
   r == 0 case and the first day, when it holds 0.
5. No stops or other filters.

Implementation notes
* r is computed from the adjusted closes: the last close divided by the one
  before it, minus 1.
* r == 0 returns None, so the current position is kept untouched (not traded).
* If there is no prior return (fewer than two valid closes), the target is 0
  (the "first day" case of rule 4).
* When r is non-zero the target weight (+1.0 or -1.0) is sent every session, as
  the rules state a target weight per decision. This also resets any drift of
  a short position back to exactly -1.0 of NAV (a small trade).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "INDA"
LONG_WEIGHT = 1.0
SHORT_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["INDA"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].dropna()
        if len(closes) < 2:
            return {TICKER: 0.0}
        prev = float(closes.iloc[-2])
        last = float(closes.iloc[-1])
        if prev <= 0.0 or not math.isfinite(prev) or not math.isfinite(last):
            return {TICKER: 0.0}
        r = last / prev - 1.0
        if r > 0.0:
            return {TICKER: LONG_WEIGHT}
        if r < 0.0:
            return {TICKER: SHORT_WEIGHT}
        return None

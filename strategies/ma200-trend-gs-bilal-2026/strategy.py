"""200-day moving-average trend rule on Goldman Sachs.

Paper: Bilal, S. (2026), "Risk, Return and Volatility Regimes in Goldman Sachs
Stock, 1999-2026: A Visual Exploratory Analysis", Figshare.
doi:10.6084/m9.figshare.35443747

Rules (meta.json "rules"):
1. Each session, compute the 200-day simple moving average of GS adjusted
   closes, using the current close and the 199 before it.
2. If the close is strictly above the 200-day SMA, the target weight in GS is
   +1.0 (fully long).
3. Otherwise the target weight is 0 and the capital stays in cash, which earns
   nothing.
4. No shorting and no leverage. The rule is expected to be in cash roughly
   25-35% of the time.
5. Decisions are made at the close on daily rebalancing, and the engine
   executes at the next session's close.
6. Until 200 sessions of history are available, hold no position.

Implementation notes
* The SMA uses the last 200 rows of ``prices``, which end at the decision
  date's close.
* The target weight is either 1.0 or 0.0. When the target state matches the
  current state (already long and still above the SMA, or flat and still not
  above it), the strategy returns ``None`` so that nothing is traded. A fully
  long position needs no re-balancing, because with no cash its weight stays
  at 1.0.
* If fewer than 200 valid closes are available, or the latest close is
  missing, the target is 0 (no position).
* lookback = 210 sessions, which is enough to hold the 200 closes.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "GS"
SMA_DAYS = 200
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 210

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].iloc[-SMA_DAYS:]
        if len(closes) < SMA_DAYS or closes.isna().any():
            target = 0.0
        else:
            sma = float(closes.mean())
            close = float(closes.iloc[-1])
            target = LONG_WEIGHT if close > sma else 0.0

        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if held == (target > 0.0):
            return None
        return {TICKER: target}

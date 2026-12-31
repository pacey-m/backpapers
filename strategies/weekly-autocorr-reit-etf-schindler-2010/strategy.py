"""200-day moving average timing of listed real estate.

Paper: Schindler, F., Rottke, N. B. and Fuess, R. (2010), "Testing the
Predictability and Efficiency of Securitized Real Estate Markets", Journal of
Real Estate Portfolio Management. doi:10.1080/10835547.2010.12089867

Rules (meta.json "rules"):
1. The paper applies the rule separately to each of 14 national listed real
   estate indices. We trade two ETFs that stand in for them, VNQ (US) and RWX
   (outside the US), each with a fixed slice of 50% of NAV (equal slices are our
   choice).
2. Every session, compute for each real estate ETF the simple arithmetic average
   of its last 200 daily closes, including today's close (including today is our
   choice).
3. An ETF's state becomes 'in' when its close is above its 200-day average (a
   break upward is the buy signal) and 'out' when its close is below it (a break
   downward is the sell signal). If the close equals the average, the previous
   state is kept (our choice).
4. An ETF that is 'in' has a weight of +50%. When an ETF is 'out', its weight is
   0 and its 50% slice is invested in the money market through BIL (the choice
   of BIL is ours), so BIL's weight is 0%, 50% or 100%. No short positions and
   no leverage are used. Each market is expected to be out of the market roughly
   a third of the time or somewhat more (our estimate).
5. On the first decision date, set each ETF's state by whether its close is
   above or below its 200-day average, without waiting for a new crossing.
6. Decide at the daily close and trade on a signal as soon as the engine allows
   (next session's close). Send new target weights only when at least one real
   estate ETF changes state (and on the first decision); otherwise return no
   change.

Implementation notes
* Closes are the engine's adjusted daily closes. BIL has no signal.
* An ETF's state is given by the most recent session on which its close differed
  from its 200-day average, which keeps the previous state on an exact tie. An
  ETF without 200 valid closes is 'out'.
* The previous state is read from the positions: a real estate ETF is held only
  while it is 'in'. With no positions at all (the first decision), target
  weights are always sent.
* When either ETF changes state, all three target weights are sent, which also
  resets the other slice to its target.
* lookback = 260 sessions: 200 for the average plus room to look back past ties.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 200
SLICE = 0.50
REAL_ESTATE = ["VNQ", "RWX"]
CASH_ETF = "BIL"


class Strategy(BaseStrategy):
    universe = ["VNQ", "RWX", "BIL"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        is_in = {t: self._is_in(prices[t]) for t in REAL_ESTATE}

        unchanged = all(is_in[t] == (t in ctx.holdings) for t in REAL_ESTATE)
        if ctx.holdings and unchanged:
            return None

        target = {t: (SLICE if is_in[t] else 0.0) for t in REAL_ESTATE}
        target[CASH_ETF] = SLICE * sum(1 for t in REAL_ESTATE if not is_in[t])
        return target

    @staticmethod
    def _is_in(close: pd.Series) -> bool:
        gap = close - close.rolling(SMA_DAYS).mean()
        decided = gap[gap.notna() & (gap != 0.0)]
        return bool(len(decided) > 0 and decided.iloc[-1] > 0.0)

"""Crisis-regime rotation among liquid alternative ETFs.

Paper: Bulajic, L. (2026), "Hedge Fund Strategy Performance Across Financial
and Geopolitical Crises: Evidence from Liquid Replication Indices", Journal of
Financial Studies. doi:10.55654/jfs.2026.11.21.14

Rules (meta.json "rules"):
1. Instruments: SPY (signal only, weight always 0), DBMF, MNA, QAI.
2. Each trading day, compute SPY's drawdown: last close divided by the maximum
   close of the last 252 sessions, minus 1.
3. Crisis regime: drawdown is -7% or worse. In that regime hold 50% DBMF and
   50% MNA.
4. Otherwise (normal and recovery regime) hold 50% MNA and 50% QAI.
5. No leverage, no shorts; weights sum to 1. Rebalance daily, so the weights
   change only when the regime flips.
6. Expected to be in the crisis regime roughly 20-25% of the time.

Implementation notes
* The 252-session window includes the decision date's close (lookback = 252).
* If fewer than 252 SPY closes are available, the strategy holds the normal
  mix (50% MNA, 50% QAI), as the extraction notes ask. Because DBMF launched
  in 2019, the engine's late start normally guarantees a full window.
* Rule 5 is read as "trade only on a regime flip": the current regime is read
  from ctx.holdings (DBMF held = crisis mix, QAI held = normal mix). When the
  signalled regime matches the one held, the strategy returns None, so the
  positions drift with prices and are not traded. When nothing is held (the
  first decision) or the regime flips, the full 50/50 target is sent.
* SPY is always given weight 0.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "SPY"
WINDOW = 252
THRESHOLD = -0.07
CRISIS = {"SPY": 0.0, "DBMF": 0.5, "MNA": 0.5, "QAI": 0.0}
NORMAL = {"SPY": 0.0, "DBMF": 0.0, "MNA": 0.5, "QAI": 0.5}


class Strategy(BaseStrategy):
    universe = ["SPY", "DBMF", "MNA", "QAI"]
    rebalance = "D"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        spy = prices[SIGNAL].dropna().iloc[-WINDOW:]
        crisis = False
        if len(spy) >= WINDOW:
            peak = float(spy.max())
            if peak > 0.0:
                crisis = float(spy.iloc[-1]) / peak - 1.0 <= THRESHOLD

        held_crisis = ctx.holdings.get("DBMF", 0.0) > 0.0
        held_normal = ctx.holdings.get("QAI", 0.0) > 0.0
        if crisis and held_crisis and not held_normal:
            return None
        if not crisis and held_normal and not held_crisis:
            return None
        return dict(CRISIS if crisis else NORMAL)

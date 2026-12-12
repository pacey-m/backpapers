"""Inditex Spanish wedding-season (April-June) premium.

Paper: Partovifar, M. A. (2026), "The Price of Calm: supply-chain proximity,
seasonality and risk in listed fashion retail. A pre-registered test of a
business narrative.", Zenodo preprint. doi:10.5281/zenodo.24635861

Rules (meta.json "rules"):
1. Universe: ITX.MC (traded long) and EWP (traded short as the Spanish market
   hedge).
2. Rebalance on the last session of each month.
3. On the last session of March, April and May, set target weights of +1.0 for
   ITX.MC and -1.0 for EWP. Gross exposure is 2, the maximum the engine allows.
4. On the last session of every other month (June through February), set both
   weights to 0, so the portfolio is flat in cash, earning nothing.
5. As a result, the long-short spread is held for about April 1 to June 30 each
   year. Trades execute at the next session's close, so each season starts and
   ends with a one-session lag.
6. No signal estimation, no volatility scaling and no stop-loss.

Implementation notes
* The target depends only on the calendar month of the decision date
  (ctx.date.month in {3, 4, 5} -> +1/-1, otherwise flat). Prices are not used,
  so a missing Madrid close on an NYSE session cannot affect the signal (the
  engine forward-fills / guarantees no missing prices in the window).
* The engine's one forced initial decision (two sessions before the start of
  reporting, late December) is not a month-end; the same month rule applies
  there, which gives a flat portfolio.
* The April and May month-end decisions re-send +1/-1, resetting the legs to
  equal size after a month of drift, as the rules state target weights at each
  of those month-ends.
* lookback is minimal because no history is needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SEASON_DECISION_MONTHS = (3, 4, 5)
LONG_WEIGHT = 1.0
HEDGE_WEIGHT = -1.0


class Strategy(BaseStrategy):
    universe = ["ITX.MC", "EWP"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if int(ctx.date.month) in SEASON_DECISION_MONTHS:
            return {"ITX.MC": LONG_WEIGHT, "EWP": HEDGE_WEIGHT}
        return {"ITX.MC": 0.0, "EWP": 0.0}

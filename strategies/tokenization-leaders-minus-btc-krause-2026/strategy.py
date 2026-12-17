"""Tokenization leaders minus Bitcoin spread.

Paper: Krause, D. (2026), "Wall Street Kept the Blockchain. Bitcoin Kept the
Roller Coaster", SSRN working paper 7716180. doi:10.2139/ssrn.7716180

Rules (meta.json "rules"):
1. Universe: long leg is JPM, GS, BLK, STT, C, ICE, CME, NDAQ; short leg is GBTC.
2. At each month-end session, set target weights: +6.25% on each of the 8
   basket stocks (50% long in total) and -50% on GBTC.
3. Gross exposure is 100% of NAV and net exposure is 0. The strategy is always
   invested and has no timing signal.
4. Weights are reset to these targets each month-end. Trades fill at the next
   session's close.

Implementation notes
* The targets are constant, so the strategy needs no price history; prices are
  only checked for a valid latest close. The engine's forced first decision
  (not a month-end) simply sets the same targets.
* Per the extraction notes, if any ticker lacks a finite, positive close on the
  decision date, that rebalance is skipped (return None, positions unchanged).
  The engine guarantees no missing prices, so this guard should never fire.
* Between month-ends the legs drift with prices; they are not re-normalised.
* Borrow costs of the GBTC short are not modelled beyond the engine's defaults.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_LEG = ["JPM", "GS", "BLK", "STT", "C", "ICE", "CME", "NDAQ"]
SHORT_LEG = "GBTC"
LONG_TOTAL = 0.50
SHORT_TOTAL = 0.50


class Strategy(BaseStrategy):
    universe = ["JPM", "GS", "BLK", "STT", "C", "ICE", "CME", "NDAQ", "GBTC"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        last = prices.iloc[-1].reindex(self.universe).to_numpy(dtype=float)
        if not (np.all(np.isfinite(last)) and np.all(last > 0.0)):
            return None
        per_stock = LONG_TOTAL / len(LONG_LEG)
        targets = {t: float(per_stock) for t in LONG_LEG}
        targets[SHORT_LEG] = -float(SHORT_TOTAL)
        return targets

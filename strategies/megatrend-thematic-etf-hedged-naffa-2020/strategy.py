"""ESG megatrend thematic ETFs hedged against global equities.

Paper: Naffa, H. and Fain, M. (2020), "Performance measurement of ESG-themed
megatrend investments in global equity markets using pure factor portfolios
methodology", PLoS ONE 15(12), e0244225. doi:10.1371/journal.pone.0244225

Rules (meta.json "rules"):
1. Universe: long basket of ICLN, PHO, MOO, ROBO and CIBR; hedge instrument ACWI.
2. At each month-end (last NYSE session), set the target weight of each of the
   five thematic ETFs to +10% of NAV (basket total +50%).
3. Set ACWI to -50% of NAV. Gross exposure is 100% and net exposure is zero.
   No signal or timing is used: the position is always on.
4. Weights are reset to these targets at each month-end rebalance. Trades fill
   at the next session's close.
5. Any ETF without a price on the decision date gets weight 0, and its slice is
   not redistributed.

Implementation notes
* rebalance = "M": the engine calls weights on the last session of each month
  (plus one forced initial decision, which is not a month-end; the same static
  targets apply there). Execution at the next session's close is the engine's.
* "Without a price" means the decision date's close is missing, non-finite or
  not positive; that ETF gets 0 and the other weights are unchanged (rule 5).
* No history is needed, so lookback is minimal.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_TICKERS = ["ICLN", "PHO", "MOO", "ROBO", "CIBR"]
HEDGE_TICKER = "ACWI"
LONG_WEIGHT = 0.10
HEDGE_WEIGHT = -0.50


class Strategy(BaseStrategy):
    universe = ["ICLN", "PHO", "MOO", "ROBO", "CIBR", "ACWI"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        last = prices.iloc[-1]
        targets = {t: LONG_WEIGHT for t in LONG_TICKERS}
        targets[HEDGE_TICKER] = HEDGE_WEIGHT
        out: dict[str, float] = {}
        for t, w in targets.items():
            price = float(last[t]) if t in last.index else float("nan")
            has_price = math.isfinite(price) and price > 0.0
            out[t] = float(w) if has_price else 0.0
        return out

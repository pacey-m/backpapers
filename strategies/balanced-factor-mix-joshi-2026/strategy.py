"""Balanced momentum, quality and low volatility factor mix.

Paper: Joshi, A. (2026), "Factor Portfolio Construction Across the Nifty 500 and
BSE 500 Universes - a comparative study", Zenodo. doi:10.5281/zenodo.25591177

Rules (meta.json "rules"):
1. The universe is three ETFs: MTUM (momentum), QUAL (quality) and USMV (low
   volatility).
2. On the last trading session of each month, set the target weight of each ETF
   to one third of NAV.
3. There is no timing signal, no short position, no hedge and no leverage: the
   portfolio stays fully invested in the three ETFs at all times.
4. Between month-ends the positions are left to drift with prices.

Implementation notes
* The weights are constant, so no price history is used and lookback is 1.
* rebalance = "M" calls weights only at month-ends, so the holdings drift in
  between. The engine's one forced initial decision (not a month-end) gets the
  same equal weights, so the portfolio is invested when reporting starts.
* The engine executes each order at the close of the session after the decision
  date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["MTUM", "QUAL", "USMV"]
WEIGHT = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["MTUM", "QUAL", "USMV"]
    rebalance = "M"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        return {ticker: WEIGHT for ticker in TICKERS}

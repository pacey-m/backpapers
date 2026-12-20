"""January effect in Asian country ETFs (Singapore, Taiwan, Hong Kong).

Paper: Chen, W., Hsueh, Y.-H., Chen, Y.-T. and Chang, C.-L. (2010),
"Investigating Seasonal Anomalies in Asian Stock Market Prices: A Stochastic
Dominance Approach". Implemented from the abstract only.

Rules (meta.json "rules"):
1. Universe: EWS, EWT and EWH, equal weight (one third each when invested).
2. At the last session of each December, set each ETF's weight to 1/3 (total
   100% long). The fill is at the next session's close, which is the first
   January session.
3. At the last session of January, set all weights to 0 (cash). The fill is at
   the next session's close.
4. Hold cash from February to December. No shorting, no leverage. The strategy
   is in cash about 11 of 12 months.
5. On every other month-end decision date, keep the current state (invested
   only if the date is a December month-end, flat otherwise).

Implementation notes
* The state depends only on the decision date: 1/3 each if the date is the last
  session of December (ctx.is_month_end and month 12), else 0. Explicit weights
  are returned on every decision, so the January month-end closes the position
  and the other month-ends confirm the flat state without trading.
* The engine's one forced initial decision (two sessions before 2018-01-01) is
  not a month-end, so it stays flat; the regular December 2017 month-end
  decision a few sessions later enters the January 2018 position.
* No price history is needed; lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["EWS", "EWT", "EWH"]
WEIGHT = 1.0 / 3.0
ENTRY_MONTH = 12


class Strategy(BaseStrategy):
    universe = ["EWS", "EWT", "EWH"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        invested = bool(ctx.is_month_end) and ctx.date.month == ENTRY_MONTH
        w = WEIGHT if invested else 0.0
        return {t: float(w) for t in TICKERS}

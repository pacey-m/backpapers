"""Winners-minus-losers momentum (3-month formation, 3-month holding).

Paper: Han, X., Sakkas, N. D., Danbolt, J. and Eshraghi, A. (2022), "Persistence
of investor sentiment and market mispricing", Financial Review 57(3), 617-640.
doi:10.1111/fire.12301

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members on that date as
   the stock universe and form a new selection. Trades execute at the next
   session's close.
2. Formation return: with m the current month-end, each stock's signal is its
   adjusted close at month-end m-1 divided by its adjusted close at month-end
   m-4, minus 1. This is a 3-month formation period followed by one skipped
   month. Stocks lacking either price or a current close are left out.
3. Rank the stocks by formation return. The buy portfolio is the highest decile
   and the sell portfolio is the lowest decile, each equal-weighted. A decile
   holds floor(N/10) of the N ranked stocks (our choice).
4. Holding period of 3 months with overlapping portfolios: hold the selections
   formed at month-ends m, m-1 and m-2, each with one third of the capital. The
   selections for m-1 and m-2 use the same formula with the dates shifted back
   one and two months. Every month the oldest selection drops out and the
   weights are reset to equal (our choice).
5. The position is the buy-minus-sell spread: within each selection the long
   side totals +1/3 of NAV and the short side -1/3, so the three together are
   100% long and 100% short before netting. A stock's weight is the sum of its
   weights across the selections. No filter, stop or volatility scaling is
   applied.

Implementation notes
* A month-end close is the close on the last session of a calendar month. It is
  not forward-filled: a stock with no price on that session lacks that price.
* The decision date is month-end m. (The engine's one forced initial decision is
  not a month-end; there the decision date stands in for it.)
* The older selections are recomputed from price history among the current
  members. "A current close" means a close on the decision date, for all three.
* Ties in formation return are broken by ticker.
* A selection that cannot be formed (too little history, or fewer than 10 ranked
  stocks) leaves its third in cash.
* Weights are shrunk by one part in a billion so that floating-point rounding
  cannot push gross exposure above the limit of 2.
* lookback = 160 sessions always contains the month-ends m-6 to m.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 3
SKIP_MONTHS = 1
HOLDING_MONTHS = 3
DECILES = 10
ROUNDING_GUARD = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 160

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        month_end = prices.loc[~months.duplicated(keep="last")]
        has_close = prices.iloc[-1].notna()

        total: dict[str, float] = {}
        for lag in range(HOLDING_MONTHS):
            end_pos = 1 + SKIP_MONTHS + lag          # month-end m-1-lag, from the end
            start_pos = end_pos + FORMATION_MONTHS   # month-end m-4-lag, from the end
            if len(month_end) < start_pos:
                continue

            signal = month_end.iloc[-end_pos] / month_end.iloc[-start_pos] - 1.0
            signal = signal[has_close]
            signal = signal[np.isfinite(signal)]
            ranked = signal.sort_index().sort_values(kind="stable")

            count = len(ranked) // DECILES
            if count == 0:
                continue

            size = ROUNDING_GUARD / (HOLDING_MONTHS * count)
            for ticker in ranked.index[-count:]:
                total[ticker] = total.get(ticker, 0.0) + size
            for ticker in ranked.index[:count]:
                total[ticker] = total.get(ticker, 0.0) - size

        return {ticker: float(w) for ticker, w in total.items() if w != 0.0}

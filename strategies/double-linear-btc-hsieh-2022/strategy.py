"""Double linear long-short policy on Bitcoin.

Paper: Hsieh, C.-H. (2022), "On Robustness of Double Linear Trading with
Transaction Costs", IEEE Control Systems Letters. doi:10.1109/lcsys.2022.3218541
(arXiv:2209.12383)

Rules (meta.json "rules"):
1. Trade only BTC-USD. Decide at every daily close (UTC calendar days) and use
   price history up to and including the decision day.
2. Keep two virtual books, a long book L and a short book S, each starting at 0.5
   (equal split, allocation constant 0.5; our choice among the values of the
   paper's family). Both start at the close of 2020-01-02, the first day of the
   paper's Bitcoin backtest. Before that date the weight is 0, and on that date
   it is also 0 because the two books are equal.
3. For each day after 2020-01-02, with X the close-to-close return of BTC-USD on
   that day, update L to L x (1 + 0.25 x (X - 0.0001)) and S to
   S x (1 - 0.25 x (X + 0.0001)). The 0.0001 is the fee rate in the paper's
   book-keeping. Money is never moved between the two books.
4. The target weight in BTC-USD is 0.25 x (L - S) / (L + S): a long position of
   25% of the long book netted against a short position of 25% of the short book,
   as a fraction of their total. It is reset every day, lies between -0.25 and
   +0.25, and the rest of the capital stays in cash.

Implementation notes
* ``expanding = True`` keeps every close since the history begins, so the
  2020-01-02 anchor stays in the data. L and S are recomputed from scratch on
  each call, so no state is kept.
* Missing prices are skipped: returns are taken between consecutive available
  closes from 2020-01-02 on.
* The fee rate in rule 3 only enters the virtual books. Actual trading costs are
  charged by the engine.
* The target is returned every day (never "no change").
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
START = pd.Timestamp("2020-01-02")
INITIAL_BOOK = 0.5
BOOK_FRACTION = 0.25
FEE_RATE = 0.0001


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = 2
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices[TICKER].dropna()
        values = close.loc[close.index >= START].to_numpy(dtype=float)
        if len(values) < 2:
            return {TICKER: 0.0}

        returns = values[1:] / values[:-1] - 1.0
        long_book = INITIAL_BOOK * float(np.prod(1.0 + BOOK_FRACTION * (returns - FEE_RATE)))
        short_book = INITIAL_BOOK * float(np.prod(1.0 - BOOK_FRACTION * (returns + FEE_RATE)))

        total = long_book + short_book
        if not np.isfinite(total) or total <= 0.0:
            return {TICKER: 0.0}
        return {TICKER: float(BOOK_FRACTION * (long_book - short_book) / total)}

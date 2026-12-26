"""Low-correlation stocks with a 45/55 stock-bond mix.

Paper: Shaukat, Z. and Ahmad, S. (2019), "Impact of Portfolio Strategies on
Portfolio Performance and Risk", International Journal of Business
Administration 10(1). doi:10.5430/ijba.v10n1p73

Rules (meta.json "rules"):
1. Rebalance at the last session of each month, using adjusted daily closes up to
   and including that date.
2. Eligible stocks are the S&P 500 members on the decision date that have a price
   on every one of the last 253 sessions and a non-zero return variance over that
   window.
3. For the eligible stocks, compute the 252 daily simple returns and the full
   matrix of pairwise Pearson correlations between them.
4. For each stock, average its correlations with all other eligible stocks
   (excluding its correlation with itself).
5. Select the 15 stocks with the lowest average correlation, breaking ties by
   ticker in alphabetical order.
6. Give each selected stock a weight of 3% (45% in stocks in total) and give IEF
   a weight of 55%. All other stocks have zero weight.
7. The portfolio is long-only, fully invested and unleveraged, and it is reset to
   these weights at every month-end. It has no market-timing signal, so it is
   never out of the market.
8. If fewer than 15 stocks are eligible, hold those that are eligible at 3% each
   and leave the rest of the stock slice in cash.

Implementation notes
* Every column of ``prices`` other than IEF is a stock candidate (that day's
  index members). Missing prices are not forward-filled.
* If the window has fewer than 253 rows, nothing is held.
* With 15 or fewer eligible stocks all of them are selected, so no correlations
  are needed (this also covers a single stock, which has no "other" stocks).
* The engine's one forced initial decision is not a month-end; the same
  calculation is applied to the latest 253 sessions there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BOND = "IEF"
PRICE_ROWS = 253  # 253 closes give 252 daily returns
N_STOCKS = 15
STOCK_WEIGHT = 0.03
BOND_WEIGHT = 0.55


class Strategy(BaseStrategy):
    universe = ["SP500", "IEF"]
    rebalance = "M"
    lookback = PRICE_ROWS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < PRICE_ROWS:
            return {}

        window = prices.iloc[-PRICE_ROWS:]
        stocks = sorted(t for t in window.columns if t != BOND)
        closes = window[stocks]
        closes = closes.loc[:, closes.notna().all()]

        returns = (closes / closes.shift(1) - 1.0).iloc[1:]
        returns = returns.loc[:, returns.max() > returns.min()]

        selected = list(returns.columns)
        n = len(selected)
        if n > N_STOCKS:
            corr = np.corrcoef(returns.to_numpy(dtype=float), rowvar=False)
            average = (corr.sum(axis=1) - np.diag(corr)) / (n - 1)
            # Columns are in alphabetical order, so a stable sort breaks ties by ticker.
            ranked = pd.Series(average, index=returns.columns).sort_values(kind="stable")
            selected = list(ranked.index[:N_STOCKS])

        target = {t: STOCK_WEIGHT for t in selected}
        target[BOND] = BOND_WEIGHT
        return target

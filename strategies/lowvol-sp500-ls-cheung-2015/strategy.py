"""Low-volatility long-short on S&P 500 stocks.

Paper: Cheung, C., Hoguet, G. R. and Ng, S. (2015), "Value, Size, Momentum,
Dividend Yield, and Volatility in China's A-Share Market", The Journal of
Portfolio Management 41(5). doi:10.3905/jpm.2015.41.5.057

Rules (meta.json "rules"):
1. Rebalance on the last session of each month, using only closes up to and
   including that date.
2. Start with the S&P 500 members on the decision date. A stock is eligible only
   if it has a valid adjusted close on each of the last 253 sessions, including
   the decision date.
3. For each eligible stock, compute the 252 daily simple returns over those
   closes. Its volatility is the sample standard deviation of these returns.
4. Rank the eligible stocks by volatility. Let n be the number of eligible
   stocks divided by 5, rounded down.
5. Go long the n stocks with the lowest volatility, each with weight +1/n (long
   leg totals +100% of NAV).
6. Go short the n stocks with the highest volatility, each with weight -1/n
   (short leg totals -100% of NAV).
7. All other stocks get zero weight. The portfolio is dollar-neutral with gross
   exposure of 200%. It is not adjusted to be beta-neutral.

Implementation notes
* A "valid" close is a non-missing, positive price. Prices are not forward-filled.
* If the window has fewer than 253 rows, or fewer than 5 stocks are eligible
  (n would be 0), the portfolio is empty.
* Volatility ties are ordered by ticker name, so the result is deterministic.
* Weights are scaled by (1 - 1e-12) only so that floating-point rounding cannot
  push gross exposure above the 2.0 limit.
* The engine's one forced initial decision is not a month-end; the same rules are
  applied to the closes available on that date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_DAYS = 252
PRICE_ROWS = RETURN_DAYS + 1
QUANTILES = 5
ROUNDING_GUARD = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = PRICE_ROWS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < PRICE_ROWS:
            return {}

        window = prices.iloc[-PRICE_ROWS:]
        eligible = window.loc[:, (window > 0.0).all()]
        n = eligible.shape[1] // QUANTILES
        if n == 0:
            return {}

        returns = eligible.pct_change().iloc[1:]
        volatility = returns.std(ddof=1)
        # Order by ticker first, then stably by volatility, to break ties by name.
        ranked = volatility.sort_index().sort_values(kind="stable")

        size = ROUNDING_GUARD / n
        target = {str(ticker): size for ticker in ranked.index[:n]}
        target.update({str(ticker): -size for ticker in ranked.index[-n:]})
        return target

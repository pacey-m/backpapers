"""Long-short 12-1 month momentum in S&P 500 stocks.

Paper: Cheung, C., Hoguet, G. R. and Ng, S. (2015), "Value, Size, Momentum,
Dividend Yield, and Volatility in China's A-Share Market", The Journal of
Portfolio Management 41(5). doi:10.3905/jpm.2015.41.5.057

Rules (meta.json "rules"):
1. Rebalance on the last session of each month (month t). A month-end close is
   the adjusted close on the last session of a calendar month.
2. The candidates are the S&P 500 members on the decision date that have a valid
   adjusted close at month-end t-12, at month-end t-1 and on the decision date.
3. For each candidate, the momentum signal is its close at month-end t-1 divided
   by its close at month-end t-12, minus 1. This is an 11-month return that
   skips the most recent month.
4. Rank the candidates by the signal and let n be the number of candidates
   divided by 5, rounded down.
5. Buy the n stocks with the highest signal, each with weight +1.0/n, so the
   long side is 100% of NAV.
6. Sell short the n stocks with the lowest signal, each with weight -1.0/n, so
   the short side is 100% of NAV.
7. All other stocks get zero weight. Positions are held until the next month-end
   rebalance.
8. If 13 month-end closes are not yet available, or there are fewer than 100
   candidates, hold no positions.

Implementation notes
* A month-end close is taken from the last row of each calendar month in the
  window. A price missing on that row stays missing (nothing is carried forward).
* The decision date's row stands for month-end t. The engine's one forced initial
  decision is not a month-end; there the latest row stands in for it.
* A valid close is a non-missing, positive price.
* Ties in the signal are ordered by ticker.
* Each weight is scaled by 0.999999 so floating-point rounding cannot push gross
  exposure above 2.
* lookback = 300 sessions always contains the 13 month-ends needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MONTH_ENDS_NEEDED = 13
QUANTILES = 5
MIN_CANDIDATES = 100
SIDE_EXPOSURE = 1.0
ROUNDING_GUARD = 0.999999


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).tail(1)
        if len(month_end) < MONTH_ENDS_NEEDED:
            return {}

        start = month_end.iloc[-13]    # month-end t-12
        recent = month_end.iloc[-2]    # month-end t-1
        latest = prices.iloc[-1]       # decision date

        valid = (start > 0) & (recent > 0) & (latest > 0)
        signal = recent[valid] / start[valid] - 1.0
        if len(signal) < MIN_CANDIDATES:
            return {}

        # Order by ticker first, then stably by signal (highest first).
        ranked = signal.sort_index().sort_values(ascending=False, kind="stable")
        n = len(ranked) // QUANTILES
        size = SIDE_EXPOSURE / n * ROUNDING_GUARD

        targets = {str(ticker): size for ticker in ranked.index[:n]}
        targets.update({str(ticker): -size for ticker in ranked.index[-n:]})
        return targets

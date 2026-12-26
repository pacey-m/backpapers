"""Cross-asset long-horizon reversal.

Paper: Battistella, A., Bertrand, J.-C., Coqueret, G. and McLoughlin, N. (2026),
"Inside Schrödinger's Box: The Multiverse of Multi-Asset Backtesting",
The Journal of Portfolio Management. doi:10.3905/jpm.2026.106

Rules (meta.json "rules"):
1. Universe: SPY, EFA, EEM, IEF, LQD, HYG, VNQ, DBC and GLD. Decide once a
   month, at the close of the last session of the month.
2. For each ETF, take the month-end adjusted closes (the last close of each
   calendar month, the current decision date being month t).
3. The signal is the cumulative return from the month-end close of month t-32 to
   the month-end close of month t-12, so the most recent 12 months are skipped.
   If the available history does not reach back to month t-32, start from the
   oldest month-end available, as long as it is month t-24 or earlier.
4. An ETF without a month-end close at month t-24 or earlier, or without one at
   month t-12, is not ranked. If fewer than six ETFs can be ranked, hold no
   positions.
5. Rank the ranked ETFs by the signal. Give each of the three with the lowest
   return a weight of +1/3 and each of the three with the highest return a
   weight of -1/3. All other ETFs get zero.
6. The portfolio is 100% long and 100% short (gross exposure 200%, net zero).
   Weights are reset to these targets at every monthly rebalance. Uninvested
   cash earns nothing.

Implementation notes
* Month-end closes are the last close of each calendar month in the window.
  Months are counted by position in that series: t is the last row, t-12 is
  13th from the end and t-32 is 33rd from the end. The first month in the window
  may be partial; its last close is still a true month-end.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for month t.
* The fallback in rule 3 applies per ETF: it starts from its first non-missing
  month-end between t-32 and t-24.
* Ties in the signal are broken by the order of the instrument list (stable
  sort).
* lookback = 700 sessions, enough to reach the month-end of t-32.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 32
MIN_START_MONTHS = 24
SKIP_MONTHS = 12
LEG_SIZE = 3
MIN_RANKED = 6
LEG_WEIGHT = 1.0 / LEG_SIZE


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "IEF", "LQD", "HYG", "VNQ", "DBC", "GLD"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        window = month_end.iloc[-(FORMATION_MONTHS + 1):]

        signals: dict[str, float] = {}
        for ticker in self.universe:
            closes = window[ticker]
            # Candidate start months: t-32 up to and including t-24.
            starts = closes.iloc[:-MIN_START_MONTHS].dropna()
            if starts.empty:
                continue
            end = closes.iloc[-(SKIP_MONTHS + 1)]
            if pd.isna(end):
                continue
            signals[ticker] = float(end / starts.iloc[0] - 1.0)

        target = {ticker: 0.0 for ticker in self.universe}
        if len(signals) < MIN_RANKED:
            return target

        ranked = sorted(signals, key=signals.get)  # ascending, stable
        for ticker in ranked[:LEG_SIZE]:
            target[ticker] = LEG_WEIGHT
        for ticker in ranked[-LEG_SIZE:]:
            target[ticker] = -LEG_WEIGHT
        return target

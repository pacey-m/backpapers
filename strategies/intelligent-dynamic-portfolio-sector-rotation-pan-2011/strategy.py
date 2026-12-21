"""Intelligent Dynamic Portfolio: bull-bear filter with sector rotation.

Paper: Pan, H. (2011), "A Basic Theory of Intelligent Finance", New Mathematics
and Natural Computation. doi:10.1142/s1793005711001895

Rules (meta.json "rules"):
1. Decide on the last session of each month, using month-end closes.
2. Bull-bear state: the market is bullish if the SPY close is above its 10-month
   simple moving average of month-end closes (the current month-end and the nine
   before it); otherwise it is bearish.
3. If bearish, put 100% of NAV in SHY. The strategy is expected to be in this
   state roughly 20-25% of the time.
4. If bullish, rank the nine sector ETFs (XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV,
   XLY) by their 6-month total return (the month-end close divided by the close
   6 months earlier, minus 1).
5. Candidates are the top 3 sectors with a positive 6-month return. Give each
   candidate 1/3 of NAV. Any slot with no candidate goes to SHY (1/3 of NAV per
   empty slot).
6. All weights are long-only and sum to 1. Rebalance fully every month; trades
   execute at the next close.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the latest "month-end" row. (The engine's forced
  initial decision is not a month-end; there the latest close stands in for it.)
* The 6-month return compares the latest month-end close with the month-end
  close six rows earlier in the month-end series.
* If fewer than 10 month-ends are in the window, nothing is traded (None).
  With lookback = 260 sessions (about 12 months) this does not happen in practice.
* SPY is only the regime signal and always gets weight 0.
* Ties in the 6-month return are broken alphabetically by ticker; a NaN return
  makes a sector ineligible.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_MONTHS = 10
MOM_MONTHS = 6
TOP_N = 3
SLOT = 1.0 / TOP_N
SIGNAL = "SPY"
DEFENSIVE = "SHY"
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]


class Strategy(BaseStrategy):
    universe = ["SPY", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "SHY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < SMA_MONTHS:
            return None

        out = {t: 0.0 for t in self.universe}

        spy_close = float(month_end[SIGNAL].iloc[-1])
        spy_sma = float(month_end[SIGNAL].iloc[-SMA_MONTHS:].mean())
        if not (spy_close > spy_sma):
            out[DEFENSIVE] = 1.0
            return out

        mom = month_end[SECTORS].iloc[-1] / month_end[SECTORS].iloc[-1 - MOM_MONTHS] - 1.0
        eligible = [
            (float(mom[t]), t)
            for t in SECTORS
            if not math.isnan(float(mom[t])) and float(mom[t]) > 0.0
        ]
        eligible.sort(key=lambda x: (-x[0], x[1]))
        picks = [t for _, t in eligible[:TOP_N]]

        for t in picks:
            out[t] = SLOT
        out[DEFENSIVE] = SLOT * (TOP_N - len(picks))
        return out

"""Up-and-down persistency: daily reversal on US, UK, Italian and German equities.

Paper: Biondo, A. E., Pluchino, A., Rapisarda, A. and Helbing, D. (2013), "Are
Random Trading Strategies More Successful than Technical Ones?", PLoS ONE.
doi:10.1371/journal.pone.0068344 (arXiv:1303.4351)

Rules (meta.json "rules"):
1. Trade four equity markets separately, using SPY (US), EWU (UK), EWI (Italy)
   and EWG (Germany). Each has its own sleeve of 25% of NAV (equal sleeves are
   our choice).
2. On every NYSE session, decide one minute before the close ("close-1"). For
   each ETF, compute the day's change: its latest price at that time minus its
   closing price on the previous session.
3. Predict the opposite direction for the next day. If the change is positive,
   set that ETF's weight to -25% (short). If the change is negative, set it to
   +25% (long).
4. If the change is exactly zero, set that ETF's weight to 0 for the next day
   (our choice).
5. Orders fill at the close, one minute after the decision. Each position is held
   until the next session's close, when it is reset from the new day's change.
   There are no other filters, stops or scaling.

Implementation notes
* The latest price is the close of the ETF's last completed 1-minute bar of the
  decision date. The previous close is its last 1-minute price of the prior
  session in the same series (adjusted for splits and dividends).
* An ETF with no price on the decision date or in the prior session gets weight 0.
* The sign of the difference is compared exactly, with no tolerance band.
* All four weights are returned on every call, so each sleeve is reset to 25%
  at every close.
* lookback = 700 one-minute bars: up to 389 bars of the current session plus at
  least the last 311 of the previous one.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLEEVE = 0.25


class Strategy(BaseStrategy):
    universe = ["SPY", "EWU", "EWI", "EWG"]
    rebalance = "I"
    decision_times = ["close-1"]
    bar = "1Min"
    fields = ["close"]
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}

        days = prices.index.normalize()
        is_current = days.date == ctx.date.date()
        is_earlier = days.date < ctx.date.date()
        if not is_current.any() or not is_earlier.any():
            return target

        current_bars = prices.loc[is_current]
        previous_bars = prices.loc[days == days[is_earlier][-1]]

        for ticker in self.universe:
            latest = current_bars[ticker].dropna()
            previous = previous_bars[ticker].dropna()
            if latest.empty or previous.empty:
                continue
            change = float(latest.iloc[-1]) - float(previous.iloc[-1])
            if change > 0.0:
                target[ticker] = -SLEEVE
            elif change < 0.0:
                target[ticker] = SLEEVE

        return target

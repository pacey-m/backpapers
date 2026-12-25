"""Treasury lead on equity and commodity futures.

Paper: Vardar, G. and Aydoğan, B. (2019), "Return and volatility spillovers
between Bitcoin and other asset classes in Turkey: Evidence from VAR-BEKK-GARCH
approach", EuroMed Journal of Business. doi:10.1108/emjb-10-2018-0066
The trading rule is an extension of the paper's return-spillover finding, not a
strategy the paper proposes or tests.

Rules (meta.json "rules"):
1. Decide on the last session of each week.
2. Signal: the past week's return of 10-year T-note futures (ZN=F), equal to its
   close on the decision date divided by its close on the last session of the
   previous calendar week, minus 1. Prices are the back-adjusted continuous
   series.
3. If the signal is positive, hold +25% of NAV in each of ES=F, NQ=F, CL=F and
   HG=F (100% gross, long).
4. If the signal is negative, hold -25% of NAV in each of ES=F, NQ=F, CL=F and
   HG=F (100% gross, short).
5. If the signal is exactly zero or cannot be computed, hold no positions.
6. ZN=F is used only for the signal and always has zero weight.
7. Weights are reset to these targets at every weekly decision. There is no
   volatility scaling, stop-loss or other filter.

Implementation notes
* The previous week's close is the last available ZN=F close dated before the
  Monday of the decision date's calendar week, so holiday-shortened weeks are
  handled without a fixed session lag.
* The signal cannot be computed if ZN=F has no price on the decision date or no
  earlier-week close in the window.
* A traded future with no price on the decision date gets zero weight; the others
  stay at 25% each.
* The engine's one forced initial decision may not fall on a week's last session;
  there the signal is the week-to-date return.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "ZN=F"
TRADED = ["ES=F", "NQ=F", "CL=F", "HG=F"]
SLICE = 0.25


class Strategy(BaseStrategy):
    universe = ["ZN=F", "ES=F", "NQ=F", "CL=F", "HG=F"]
    rebalance = "W"
    lookback = 20

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in self.universe}

        monday = ctx.date.normalize() - pd.Timedelta(days=ctx.date.day_of_week)
        bond = prices[SIGNAL]
        current = bond.iloc[-1]
        earlier = bond[bond.index < monday].dropna()
        if pd.isna(current) or earlier.empty:
            return flat

        signal = float(current) / float(earlier.iloc[-1]) - 1.0
        if signal > 0.0:
            target = SLICE
        elif signal < 0.0:
            target = -SLICE
        else:
            return flat

        latest = prices.iloc[-1]
        for ticker in TRADED:
            if pd.notna(latest[ticker]):
                flat[ticker] = target
        return flat

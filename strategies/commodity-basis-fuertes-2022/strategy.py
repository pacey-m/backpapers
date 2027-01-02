"""Commodity futures term structure long-short (weekly basis quartiles).

Paper: Fuertes, A.-M., Liu, Z. and Tang, W. (2022), "Risk-neutral skewness and
commodity futures pricing", Journal of Futures Markets 42(4), 751-785.
doi:10.1002/fut.22308

Rules (meta.json "rules"):
1. Universe: 18 commodity futures: cocoa (CJ=F), coffee (KT=F), corn (ZC=F),
   cotton (TT=F), soybean meal (ZM=F), soybean oil (ZL=F), soybeans (ZS=F),
   sugar (YO=F), wheat (ZW=F), RBOB gasoline (RB=F), heating oil (HO=F), WTI
   crude oil (CL=F), natural gas (NG=F), feeder cattle (GF=F), lean hogs (HE=F),
   live cattle (LE=F), gold (GC=F) and silver (SI=F).
2. The portfolio is re-formed once a week from Tuesday's daily observation. If a
   week has no Tuesday session, the first session after Tuesday in that week is
   used (our choice). On every other day the positions are left unchanged.
   Orders fill at the close of the session after the decision.
3. Signal for each market on the decision date: the scaled basis,
   log(front-contract price / second-contract price) divided by the time between
   the two maturities. Use the engine's annualised roll yield (front against next
   contract, positive = backwardation), which ranks markets by this quantity. A
   market with no value on that date is left out of that week's sort (our choice).
4. Sort the markets with a value by the signal. With N such markets, take
   n = floor(N / 4) per side (our choice; 4 when all 18 are available). Buy the
   n markets with the highest basis (most backwardated) and short the n with the
   lowest basis (most contangoed). Break ties by ticker order (our choice).
5. Fully collateralised, equal weights: each long gets +0.5 / n of NAV and each
   short -0.5 / n, so the long side totals +50%, the short side -50% and gross
   notional exposure is 100%. All other markets have zero weight.
6. Hold the positions until the next weekly decision, when the ranking is redone
   from the latest signal and the weights are reset.

Implementation notes
* A decision day is a session on Tuesday or later whose previous session is
  either in an earlier ISO week or on a Monday. "No change" (None) otherwise.
* The signal is ctx.carry on the decision date only: no averaging and no forward
  filling. Missing or non-finite values are left out.
* Markets are sorted ascending by (roll yield, ticker), with tickers compared
  alphabetically. The first n are shorted and the last n are bought.
* With fewer than 4 markets (n = 0) every weight is zero.
* The engine's forced initial decision gets no special treatment: if it is not a
  weekly decision day, nothing is held until the next one.
* Only the last two rows of prices are needed, to find the previous session.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TUESDAY = 1            # day_of_week: Monday = 0
BUCKETS = 4            # quartiles
SIDE_EXPOSURE = 0.5    # notional per side, as a fraction of NAV


class Strategy(BaseStrategy):
    universe = [
        "CJ=F", "KT=F", "ZC=F", "TT=F", "ZM=F", "ZL=F", "ZS=F", "YO=F", "ZW=F",
        "RB=F", "HO=F", "CL=F", "NG=F", "GF=F", "HE=F", "LE=F", "GC=F", "SI=F",
    ]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if not self._is_decision_day(prices.index):
            return None

        ranked = sorted(
            (float(ctx.carry[t]), t)
            for t in self.universe
            if t in ctx.carry and np.isfinite(ctx.carry[t])
        )
        target = {t: 0.0 for t in self.universe}
        n = len(ranked) // BUCKETS
        if n == 0:
            return target

        for _, ticker in ranked[-n:]:
            target[ticker] = SIDE_EXPOSURE / n
        for _, ticker in ranked[:n]:
            target[ticker] = -SIDE_EXPOSURE / n
        return target

    def _is_decision_day(self, sessions: pd.DatetimeIndex) -> bool:
        """True on the first session on or after Tuesday in its ISO week."""
        if len(sessions) < 2:
            return False
        today, previous = sessions[-1], sessions[-2]
        if today.day_of_week < TUESDAY:
            return False
        new_week = tuple(previous.isocalendar())[:2] != tuple(today.isocalendar())[:2]
        return new_week or previous.day_of_week < TUESDAY

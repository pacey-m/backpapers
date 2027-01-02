"""Commodity rank effect: low minus high normalised futures prices.

Paper: Fernholz, R. T. and Koch, C. (2016), "The Rank Effect for Commodities",
arXiv:1607.07510. https://arxiv.org/abs/1607.07510

Rules (meta.json "rules"):
1. Universe: the 20 commodity futures CL, HO, RB, NG, GC, SI, HG, PL, ZC, ZS, ZW,
   ZM, ZL, LE, HE, GF, KT, YO, CJ and TT (front contract), the markets among the
   paper's 30 that are available.
2. Normalised price: all markets are set equal on one fixed base date, the first
   session in the available history on which all 20 have a price (our choice),
   using an expanding window afterwards. Because the futures series are
   back-adjusted, the log normalised quoted price on day t is estimated (our
   choice) as ln(adjusted close on t / adjusted close on the base date) minus the
   sum, over every session after the base date up to and including t, of that
   market's annualised roll yield divided by 252.
3. No positions are taken until at least 20 sessions have passed since the base
   date.
4. On each trading day, rank all markets with available data by their normalised
   price on that day, from lowest to highest.
5. Long leg: hold the lowest-ranked fifth (4 of 20 markets) with equal weights of
   +25% of NAV each, 100% in total.
6. Short leg: sell the highest-ranked fifth (4 of 20 markets) with equal weights
   of -25% of NAV each, -100% in total. All other markets have zero weight.
7. Re-rank and reset both legs to equal weights every trading day; trades are
   executed at the next session's close.

Implementation notes
* ``expanding = True``: ``prices`` holds every session since all markets are
  priced, so the base date (the first row with all 20 prices) does not move.
* Prices are forward-filled. A missing roll yield takes the last available value,
  or 0 if there is none yet. Roll yields are not clipped or smoothed.
* Only markets with a price on the decision date are ranked. A market whose price
  ratio to the base date is not positive has no logarithm and is left out.
* Each leg holds n = round(0.2 * N) of the N ranked markets at 1/n each (n = 4
  when N = 20). Ties are broken by the order of the instrument list.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_SESSIONS = 20
LEG_FRACTION = 0.2
DAYS_PER_YEAR = 252.0


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "HO=F", "RB=F", "NG=F",
        "GC=F", "SI=F", "HG=F", "PL=F",
        "ZC=F", "ZS=F", "ZW=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "D"
    lookback = MIN_SESSIONS + 1
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}
        closes = prices[self.universe]
        complete = closes.notna().all(axis=1).to_numpy()
        if ctx.carry_history is None or not complete.any():
            return target
        base = int(complete.argmax())
        if len(closes) - 1 - base < MIN_SESSIONS:
            return target

        roll_yield = (
            ctx.carry_history.reindex(columns=self.universe)
            .ffill()
            .reindex(prices.index, method="ffill")
            .fillna(0.0)
        )
        accumulated_roll = roll_yield.iloc[base + 1:].sum() / DAYS_PER_YEAR

        filled = closes.ffill()
        relative = filled.iloc[-1] / filled.iloc[base]
        signal = np.log(relative.where(relative > 0.0)) - accumulated_roll
        signal = signal.where(closes.iloc[-1].notna()).dropna()

        n = int(round(LEG_FRACTION * len(signal)))
        if n == 0:
            return target
        ranked = signal.sort_values(kind="stable").index
        for ticker in ranked[:n]:
            target[ticker] = 1.0 / n
        for ticker in ranked[-n:]:
            target[ticker] = -1.0 / n
        return target

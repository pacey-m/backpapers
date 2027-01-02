"""Commodity futures 52-week momentum long-short.

Paper: Fuertes, A.-M., Liu, Z. and Tang, W. (2022), "Risk-neutral skewness and
commodity futures pricing", Journal of Futures Markets 42(4), 751-785.
doi:10.1002/fut.22308

Rules (meta.json "rules"):
1. Universe: 18 commodity futures (CJ, KT, ZC, TT, ZM, ZL, ZS, YO, ZW, RB, HO,
   CL, NG, GF, HE, LE, GC, SI), front contract, using returns from the
   back-adjusted price series.
2. Timing: the weekly observation is the Tuesday close. Portfolios are formed
   once a week on that observation. If Tuesday is not a session, use the next
   session of the same week (our choice). On all other days nothing is changed.
3. Signal: for each market, take the log returns between consecutive weekly
   observations and average the most recent 52, ending with the observation on
   the decision date (equal to the log of the current price over the price 52
   weekly observations earlier, divided by 52). A market without 52 weekly
   returns is left out that week.
4. Selection: rank the eligible markets by this average. With N eligible
   markets, each quartile holds N/4 rounded down (our choice), which is 4 when
   all 18 are available. Buy the top quartile and short the bottom quartile.
5. Weights: equal weights within each leg. The long leg totals +50% of NAV and
   the short leg -50% of NAV (gross exposure 100%). All other markets have zero
   weight.
6. Holding: keep the positions until the next weekly observation, then re-rank
   and rebalance to the new equal weights.

Implementation notes
* The weekly observation is the first session of each ISO week (Monday to
  Sunday) that falls on Tuesday or later. The history of observations is built
  from the price index with the same definition.
* A market's missing price is forward-filled to the observation date. It needs a
  real price at or before the observation 52 weeks earlier (53 observations in
  total), and is skipped if either end price is missing or non-positive.
* Ranking ties are broken by ticker (alphabetical order).
* With fewer than 4 eligible markets, nothing is held.
* The portfolio starts at the first weekly observation in the backtest.
* lookback = 280 sessions comfortably covers 53 weekly observations.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RANK_WEEKS = 52
FIRST_OBSERVATION_DAY = 1  # Tuesday (Monday = 0)
QUANTILES = 4
LEG_WEIGHT = 0.50


class Strategy(BaseStrategy):
    universe = [
        "CJ=F", "KT=F", "ZC=F", "TT=F", "ZM=F", "ZL=F", "ZS=F", "YO=F", "ZW=F",
        "RB=F", "HO=F", "CL=F", "NG=F", "GF=F", "HE=F", "LE=F", "GC=F", "SI=F",
    ]
    rebalance = "D"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        sessions = prices.index
        late_enough = sessions[sessions.day_of_week >= FIRST_OBSERVATION_DAY]
        observations = late_enough[~late_enough.to_period("W").duplicated()]
        if len(observations) == 0 or observations[-1] != sessions[-1]:
            return None
        if len(observations) < RANK_WEEKS + 1:
            return {}

        filled = prices.ffill()
        now = filled.loc[observations[-1]]
        then = filled.loc[observations[-(RANK_WEEKS + 1)]]

        signal: dict[str, float] = {}
        for ticker in self.universe:
            current = float(now[ticker])
            past = float(then[ticker])
            # NaN fails both comparisons, so missing prices are skipped too.
            if current > 0.0 and past > 0.0:
                signal[ticker] = math.log(current / past) / RANK_WEEKS

        size = len(signal) // QUANTILES
        if size == 0:
            return {}

        ranked = sorted(signal, key=lambda ticker: (-signal[ticker], ticker))
        weight = LEG_WEIGHT / size
        target = {ticker: weight for ticker in ranked[:size]}
        target.update({ticker: -weight for ticker in ranked[-size:]})
        return target

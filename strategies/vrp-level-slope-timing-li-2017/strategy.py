"""VRP level and term-structure slope timing of SPY.

Paper: Li, J. and Zinna, G. (2017), "The Variance Risk Premium: Components,
Term Structures, and Stock Return Predictability", Journal of Business and
Economic Statistics. doi:10.1080/07350015.2016.1191502

Rules (meta.json "rules"):
1. Decide on the last session of each week, using closes up to and including
   that day.
2. Variance risk premium proxy: VRP = (VIX/100)^2 - RV, where RV = (sum of
   squared SPY daily log returns over the last 21 sessions) * 252/21.
3. Slope proxy: S = VIX3M / VIX - 1. Positive means contango; negative means
   backwardation (inverted).
4. Compute the median of the weekly-sampled VRP values over the trailing 500
   sessions (or all available history if shorter, with at least 250 sessions
   required).
5. Go long SPY with weight 1.0 if VRP is above that trailing median AND S >= 0.
   Otherwise hold cash (weight 0).
6. No shorting. Cash earns nothing. Expected to be out of the market roughly
   40-50% of weeks.
7. ^VIX and ^VIX3M always have weight 0.

Implementation notes
* The three series share the engine's NYSE index. ^VIX and ^VIX3M are
  forward-filled by at most 3 sessions; if either is still missing on the
  decision date, or SPY is missing, the strategy holds cash.
* The daily VRP series is computed wherever all inputs exist. The trailing
  window is the last 500 sessions with a valid VRP; fewer than 250 such
  sessions means cash.
* Weekly sampling: the last valid VRP of each calendar week in the window. The
  decision date's own VRP is the latest weekly sample and is included in the
  median (simplest reading of "trailing"). The forced first decision may not be
  a week-end; its partial week is sampled at its last session.
* "Above" the median is strict (VRP > median).
* lookback = 525 sessions: 22 prices for the first 21-day RV plus 500 VRP values.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RV_WINDOW = 21
MEDIAN_WINDOW = 500
MIN_HISTORY = 250
MAX_FFILL = 3
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SPY", "^VIX", "^VIX3M"]
    rebalance = "W"
    lookback = 525

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {"SPY": 0.0, "^VIX": 0.0, "^VIX3M": 0.0}

        spy = prices["SPY"]
        vix = prices["^VIX"].ffill(limit=MAX_FFILL)
        vix3m = prices["^VIX3M"].ffill(limit=MAX_FFILL)

        log_ret = np.log(spy).diff()
        rv = (log_ret ** 2).rolling(RV_WINDOW).sum() * 252.0 / RV_WINDOW
        vrp_all = (vix / 100.0) ** 2 - rv

        vrp_now = vrp_all.iloc[-1]
        vix_now = vix.iloc[-1]
        vix3m_now = vix3m.iloc[-1]
        if (
            pd.isna(vrp_now)
            or pd.isna(vix_now)
            or pd.isna(vix3m_now)
            or vix_now <= 0.0
        ):
            return cash

        vrp = vrp_all.dropna().iloc[-MEDIAN_WINDOW:]
        if len(vrp) < MIN_HISTORY:
            return cash

        weekly = vrp.groupby(vrp.index.to_period("W")).last()
        median = float(weekly.median())
        slope = float(vix3m_now) / float(vix_now) - 1.0

        if float(vrp_now) > median and slope >= 0.0:
            return {"SPY": LONG_WEIGHT, "^VIX": 0.0, "^VIX3M": 0.0}
        return cash

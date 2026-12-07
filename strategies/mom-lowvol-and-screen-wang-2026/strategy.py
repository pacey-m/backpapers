"""Momentum AND low-volatility Boolean screen (long-short).

Paper: Wang, Z., Rachev, S. T. and Fabozzi, F. J. (2026), "The Logic of Factor
Portfolios: Boolean Rules, Interactions, and Trading Costs", arXiv:2611.09834.

Rules (meta.json "rules"):
1. Universe: on each month-end decision date (last session of the month), take
   that day's S&P 500 members. Keep only stocks with at least 253 sessions of
   non-missing adjusted closes up to and including the decision date.
2. Momentum signal (MOM): close 21 sessions before the decision date divided by
   the close 252 sessions before, minus 1. This is the 12-month return skipping
   the most recent month.
3. Volatility signal (VOL): standard deviation of the last 21 daily simple
   returns ending on the decision date.
4. Rank each signal across the eligible stocks, using average ranks for ties,
   and divide by the number of eligible stocks N to get u in (0,1].
5. Median literals: x_MOM = 1 if u_MOM > 0.5 (high momentum). x_LOWVOL = 1 if
   the volatility rank u_VOL <= 0.5 (low-volatility half).
6. Long leg: x_MOM = 1 AND x_LOWVOL = 1. Short leg: x_MOM = 0 AND x_LOWVOL = 0
   (low momentum and high volatility).
7. Weights: each long-leg stock gets +1/(number of long stocks); each short-leg
   stock gets -1/(number of short stocks). Net 0, gross 2.
8. All other stocks get weight 0. If either leg is empty, hold no positions.
9. Hold the weights until the next month-end decision date.

Implementation notes
* Eligibility reads rule 1 as "the last 253 rows of the window are all priced"
  (complete data over the whole signal window); other stocks are dropped
  before ranking, and N counts the stocks that remain with finite signals.
* Row -1 is the decision date, row -22 is 21 sessions before, row -253 is 252
  sessions before.
* VOL uses the sample standard deviation (ddof=1); the ranking does not depend
  on the choice of ddof.
* The engine's forced first decision (not a month-end) applies the same rules
  to the latest close. With no eligible stocks or an empty leg, return {}
  (all weights 0).
* Members leaving the index simply drop out of the next target (the engine
  sells them).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 253      # sessions of non-missing closes required (t-252 .. t)
SKIP = 21          # momentum skips the most recent 21 sessions
VOL_WINDOW = 21    # daily returns in the volatility signal
MEDIAN = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < HISTORY:
            return {}
        window = prices.iloc[-HISTORY:]
        px = window.loc[:, window.notna().all()]
        if px.shape[1] == 0:
            return {}

        mom = px.iloc[-(SKIP + 1)] / px.iloc[-HISTORY] - 1.0
        recent = px.iloc[-(VOL_WINDOW + 1):].to_numpy(dtype=float)
        rets = recent[1:] / recent[:-1] - 1.0
        vol = pd.Series(np.std(rets, axis=0, ddof=1), index=px.columns)

        signals = pd.DataFrame({"mom": mom, "vol": vol})
        signals = signals[np.isfinite(signals).all(axis=1)]
        n = len(signals)
        if n == 0:
            return {}

        u_mom = signals["mom"].rank(method="average") / n
        u_vol = signals["vol"].rank(method="average") / n
        x_mom = u_mom > MEDIAN
        x_lowvol = u_vol <= MEDIAN

        longs = sorted(signals.index[x_mom & x_lowvol])
        shorts = sorted(signals.index[~x_mom & ~x_lowvol])
        if not longs or not shorts:
            return {}

        w_long = 1.0 / len(longs)
        w_short = -1.0 / len(shorts)
        out: dict[str, float] = {str(t): float(w_long) for t in longs}
        out.update({str(t): float(w_short) for t in shorts})
        return out

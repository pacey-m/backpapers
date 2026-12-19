"""G10 carry trade with a liquidity-stress filter.

Paper: Abankwa, S. and Blenman, L. P. (2021), "Measuring liquidity risk effects
on carry trades across currencies and regimes", Journal of Multinational
Financial Management. doi:10.1016/j.mulfin.2021.100683

Rules (meta.json "rules"):
1. Universe: the nine USD pairs listed in instruments. For each pair, read the
   annual interest-rate difference earned by being long the pair on the
   decision date (the carry score).
2. At each month-end, rank the nine pairs by carry score. Go long the 3 pairs
   with the highest score and short the 3 pairs with the lowest score. Each leg
   has weight magnitude 1/6, so gross exposure is 1.0 and the book is
   dollar-neutral in count. The middle 3 pairs get weight 0.
3. Stress proxy: build the daily return series of the carry portfolio, using
   the current month's long and short selections applied to the past 260
   weekdays of pair returns. Compute its 20-weekday realized volatility and
   compare it with the distribution of the same 20-day volatility over the
   previous 520 weekdays (or all available history if shorter).
4. If the current 20-day volatility is above the 80th percentile of that
   distribution, set all weights to 0 (flat) until the next month-end.
   Otherwise hold the carry weights.
5. The strategy is expected to be flat roughly 20% of the time. Positions are
   held unchanged between month-ends.

Implementation notes
* Carry score = ctx.carry[pair] = r(base) - r(quote), i.e. the rate difference
  earned by a long position in the pair. If any pair's carry is missing, the
  strategy holds nothing.
* Ties in the ranking are broken by ticker name (alphabetical) so the result is
  deterministic.
* The carry portfolio's daily return is the sum over pairs of today's weights
  times each pair's daily spot return, over the last 260 weekday returns
  (261 prices, hence lookback = 261). A missing return counts as 0 in that sum.
  The 20-day rolling standard deviation (sample, ddof=1) of that series gives
  241 values; the last is the "current" volatility and the earlier ones (at
  most 520, here all 240 available) form the distribution. Since only 260
  weekdays of returns are built (rule 3), the "all available history if
  shorter" clause applies.
* "Above the 80th percentile" is a strict comparison with numpy's linear
  quantile of the distribution.
* Per the extraction notes: with fewer than 260 weekday returns, or fewer than
  120 previous rolling-volatility observations, the filter is skipped and the
  carry weights are held.
* Between month-ends the engine holds positions (rebalance "M"), so a flat
  decision stays flat until the next month-end.
* Computation is done in plain numpy for speed.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_LEG = 3
LEG_WEIGHT = 1.0 / 6.0
RETURN_WINDOW = 260
VOL_WINDOW = 20
DIST_WINDOW = 520
MIN_DIST_OBS = 120
PERCENTILE = 0.80

UNIVERSE = [
    "EUR_USD",
    "GBP_USD",
    "AUD_USD",
    "NZD_USD",
    "USD_JPY",
    "USD_CHF",
    "USD_CAD",
    "USD_NOK",
    "USD_SEK",
]


class Strategy(BaseStrategy):
    universe = list(UNIVERSE)
    rebalance = "M"
    lookback = RETURN_WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        scores: list[tuple[float, str]] = []
        for t in UNIVERSE:
            c = ctx.carry.get(t)
            if c is None:
                return {}
            c = float(c)
            if not math.isfinite(c):
                return {}
            scores.append((-c, t))
        ranked = [t for _, t in sorted(scores)]

        carry_w = {t: 0.0 for t in UNIVERSE}
        for t in ranked[:N_LEG]:
            carry_w[t] = LEG_WEIGHT
        for t in ranked[-N_LEG:]:
            carry_w[t] = -LEG_WEIGHT

        px = prices[UNIVERSE].to_numpy(dtype=float)
        if px.shape[0] < RETURN_WINDOW + 1:
            return carry_w
        px = px[-(RETURN_WINDOW + 1):]
        with np.errstate(divide="ignore", invalid="ignore"):
            rets = px[1:] / px[:-1] - 1.0
        rets = np.where(np.isfinite(rets), rets, 0.0)

        w = np.array([carry_w[t] for t in UNIVERSE], dtype=float)
        port = rets @ w

        n_vol = len(port) - VOL_WINDOW + 1
        if n_vol < 2:
            return carry_w
        vol = np.empty(n_vol)
        for i in range(n_vol):
            vol[i] = np.std(port[i:i + VOL_WINDOW], ddof=1)

        current = float(vol[-1])
        dist = vol[:-1][-DIST_WINDOW:]
        if len(dist) < MIN_DIST_OBS:
            return carry_w

        threshold = float(np.quantile(dist, PERCENTILE))
        if current > threshold:
            return {t: 0.0 for t in UNIVERSE}
        return carry_w

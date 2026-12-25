"""Weekly cross-asset futures reversal.

Paper: Lehmann, B. N. (1990), "Fads, Martingales, and Market Efficiency",
The Quarterly Journal of Economics 105(1), 1-28. doi:10.2307/2937816
(The paper studies US stocks; applying its contrarian rule to futures is an
extension, see meta.json "replication".)

Rules (meta.json "rules"):
1. Trade on the last session of each week. The universe is the 18 futures ES=F,
   NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F,
   HE=F, 6E=F, 6J=F, 6B=F and 6A=F, using the back-adjusted front-contract
   closes.
2. For each market, compute the past-week return r = P(t) / P(w) - 1, where t is
   the decision date and w is the last session of the previous calendar week.
3. For each market, estimate daily volatility s as the sample standard deviation
   of the last 60 daily simple returns up to and including t.
4. Compute the volatility-scaled weekly return z = r / (s * sqrt(5)).
5. A market is eligible if it has a price at t and at w, all 60 daily returns are
   available and finite, and s is greater than zero. If fewer than 10 markets
   are eligible, hold no positions.
6. Let zbar be the equal-weighted average of z over the eligible markets. Each
   eligible market gets a raw weight of -(z - zbar) / s, so relative losers are
   bought, relative winners are shorted, and positions are smaller in more
   volatile markets.
7. Scale all raw weights by one common factor so that the sum of their absolute
   values (gross notional exposure) equals 2.0 times NAV. Ineligible markets get
   weight 0.
8. Hold the positions until the next week-end, when they are recomputed from
   scratch. There is no other filter, stop or cap.

Implementation notes
* w is the latest row dated before the Monday of t's week (that is, in an earlier
  ISO week), so holiday-shortened weeks are handled.
* The 60 returns come from the last 61 rows. Missing prices are not
  forward-filled, and a market with a missing or non-positive price among those
  rows is ineligible.
* Gross exposure is scaled to 1.999999 rather than 2.0, so that floating-point
  rounding cannot breach the engine's limit.
* The engine's forced first decision may not be a week-end; the same formulas
  apply, with w still the last session of the previous week.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 60
WEEK_DAYS = 5
MIN_ELIGIBLE = 10
GROSS = 1.999999


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "SI=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F", "LE=F", "HE=F", "6E=F", "6J=F", "6B=F", "6A=F",
    ]
    rebalance = "W"
    lookback = 70

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in self.universe}

        week_start = ctx.date.normalize() - pd.Timedelta(days=ctx.date.day_of_week)
        earlier = prices.loc[prices.index < week_start, self.universe]
        window = prices[self.universe].iloc[-(VOL_WINDOW + 1):]
        if earlier.empty or len(window) < VOL_WINDOW + 1:
            return flat

        price_t = window.iloc[-1]
        price_w = earlier.iloc[-1]
        daily = (window / window.shift(1) - 1.0).iloc[1:]

        weekly = price_t / price_w - 1.0
        vol = daily.std(ddof=1)

        complete = (window > 0.0).all() & np.isfinite(daily).all()
        eligible = (
            complete
            & (price_w > 0.0)
            & np.isfinite(weekly)
            & np.isfinite(vol)
            & (vol > 0.0)
        )
        names = [ticker for ticker in self.universe if bool(eligible[ticker])]
        if len(names) < MIN_ELIGIBLE:
            return flat

        s = vol[names]
        z = weekly[names] / (s * math.sqrt(WEEK_DAYS))
        raw = -(z - z.mean()) / s
        total = float(raw.abs().sum())
        if not math.isfinite(total) or total <= 0.0:
            return flat

        scaled = raw * (GROSS / total)
        return {**flat, **{ticker: float(scaled[ticker]) for ticker in names}}

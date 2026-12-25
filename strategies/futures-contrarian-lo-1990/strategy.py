"""Cross-asset futures weekly contrarian.

Paper: Lo, A. W. and MacKinlay, A. C. (1990), "When are Contrarian Profits Due
to Stock Market Overreaction?", Review of Financial Studies 3(2), 175-205.
doi:10.3386/w2977

Rules (meta.json "rules"):
1. Universe: the 16 futures ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F,
   ZC=F, ZS=F, ZW=F, LE=F, 6E=F, 6J=F, 6B=F and 6A=F. The strategy decides on
   the last session of each week.
2. For each market, the weekly return r_i is the adjusted close on the decision
   date divided by the adjusted close on the last session of the previous
   calendar week, minus 1.
3. For each market, the volatility sigma_i is the sample standard deviation of
   its last 60 daily simple returns up to and including the decision date,
   annualised by multiplying by the square root of 252.
4. A market is eligible on a date if it has both weekly closes and 60 daily
   returns, and sigma_i is finite and above zero. If fewer than 8 markets are
   eligible, hold no positions.
5. Standardise each eligible weekly return: z_i = r_i / (sigma_i * sqrt(5/252)).
6. Compute the equal-weighted mean of z_i across all eligible markets, and each
   market's relative return d_i = z_i minus that mean.
7. Set the raw position to -d_i / sigma_i, so that relative losers are bought,
   relative winners are sold, and more volatile markets get smaller notional
   positions.
8. Multiply all raw positions by one common factor so that the sum of absolute
   weights equals 2.0 (notional exposure as a fraction of NAV). If all raw
   positions are zero, hold nothing. Ineligible markets get weight 0.
9. Hold the positions until the next weekly decision, then recompute them from
   scratch.

Implementation notes
* Calendar weeks are periods ending Friday. The previous week's close is the
  last row of the window that falls before the decision date's week.
* Non-positive or non-finite prices are treated as missing. A market with no
  price on the decision date or at the previous week's end is ineligible.
* Daily returns are computed on each market's non-missing prices.
* Gross exposure is scaled to 2.0 - 1e-9 so that floating-point rounding cannot
  push it above 2.
* lookback = 90 sessions (61 prices give the 60 daily returns, with a margin for
  missing prices).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 60
MIN_MARKETS = 8
DAYS_PER_YEAR = 252.0
DAYS_PER_WEEK = 5.0
GROSS = 2.0 - 1e-9


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F", "LE=F", "6E=F", "6J=F", "6B=F", "6A=F",
    ]
    rebalance = "W"
    lookback = 90

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        clean = prices.where(np.isfinite(prices) & (prices > 0))
        week = clean.index.to_period("W-FRI")
        earlier = clean.loc[week < week[-1]]
        if earlier.empty:
            return flat
        close = clean.iloc[-1]
        previous_close = earlier.iloc[-1]

        z_scores: dict[str, float] = {}
        vols: dict[str, float] = {}
        for ticker in self.universe:
            now_price = float(close[ticker])
            then_price = float(previous_close[ticker])
            if not (math.isfinite(now_price) and math.isfinite(then_price)):
                continue
            daily = clean[ticker].dropna().pct_change().dropna()
            if len(daily) < VOL_WINDOW:
                continue
            sigma = float(daily.iloc[-VOL_WINDOW:].std(ddof=1)) * math.sqrt(DAYS_PER_YEAR)
            if not (math.isfinite(sigma) and sigma > 0.0):
                continue
            weekly_return = now_price / then_price - 1.0
            vols[ticker] = sigma
            z_scores[ticker] = weekly_return / (sigma * math.sqrt(DAYS_PER_WEEK / DAYS_PER_YEAR))

        if len(z_scores) < MIN_MARKETS:
            return flat

        mean_z = sum(z_scores.values()) / len(z_scores)
        raw = {t: -(z - mean_z) / vols[t] for t, z in z_scores.items()}
        total = sum(abs(v) for v in raw.values())
        if not (math.isfinite(total) and total > 0.0):
            return flat

        scale = GROSS / total
        return {**flat, **{t: float(v * scale) for t, v in raw.items()}}

"""Two centuries of trend following: 5-month EMA trend on futures.

Paper: Lempérière, Y., Deremble, C., Seager, P., Potters, M. and Bouchaud, J.-P.
(2014), "Two centuries of trend following", The Journal of Investment
Strategies. doi:10.21314/jois.2014.043 (arXiv:1404.3274)

Rules (meta.json "rules"):
1. At each month-end, compute from the monthly series of back-adjusted month-end
   closes of each future (last session of the month) an exponential moving
   average of prices with decay of 5 months (alpha = 1 - exp(-1/5)), over the
   monthly closes up to the previous month-end (excluding the current close).
   Use about 36 months of history.
2. Compute sigma as the exponential moving average, with the same 5-month decay,
   of absolute monthly price changes (differences of back-adjusted month-end
   closes), up to the current month-end.
3. Signal s = (current month-end close - EMA of previous closes) / sigma.
   Direction = sign(s): long if positive, short if negative.
4. Raw position for each market = direction / sigma_returns, where sigma_returns
   is sigma divided by the current price (about the monthly percentage vol).
   Scale positions so each market has equal risk:
   weight_i = direction_i * (target / vol_i).
5. Choose the overall scale so that the portfolio's gross exposure (sum of
   absolute weights) is 2.0 at most; concretely
   weight_i = direction_i * (1/vol_i) / sum_j(1/vol_j) * 2.0
   where vol_j is the monthly vol percent. Hold until the next month-end.

Implementation notes
* Month-end closes are the last close of each calendar month in the window; the
  decision date's close is the last row (the "current month-end close"). The
  engine's forced first decision is not a month-end; there the latest close
  stands in for it.
* History: the last 37 monthly closes (36 previous month-ends + the current one).
  lookback = 800 sessions (about 38 months) always covers them.
* EMAs use pandas ewm(alpha=1-exp(-1/5), adjust=False), i.e. the recursion
  EMA_t = alpha * x_t + (1 - alpha) * EMA_{t-1}, seeded with the first value of
  the 36-month window (simplest reading of "about 36 months of history").
* vol_i = sigma_i / current price. The current price of a back-adjusted series
  is a real settlement price; if it is not positive (e.g. crude oil in April
  2020), or sigma is zero or not finite, the percentage vol is undefined and the
  market is skipped (weight 0, excluded from the sum over j).
* Markets with fewer than 12 monthly closes are skipped (a data guard; with this
  lookback it never triggers).
* A market with s exactly 0 gets weight 0 but stays in the denominator sum_j, as
  the formula in rule 5 is written; gross exposure is then slightly below 2.0.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

DECAY_MONTHS = 5.0
ALPHA = 1.0 - math.exp(-1.0 / DECAY_MONTHS)
HISTORY_MONTHS = 36
MIN_MONTHS = 12
GROSS = 2.0


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "RTY=F",
        "ZN=F", "ZB=F", "ZF=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F",
        "CL=F", "NG=F", "ZC=F", "ZW=F", "YO=F", "LE=F", "HG=F", "GC=F",
    ]
    rebalance = "M"
    lookback = 800

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        monthly = prices.groupby(prices.index.to_period("M")).last()
        monthly = monthly.iloc[-(HISTORY_MONTHS + 1):]

        directions: dict[str, float] = {}
        inv_vols: dict[str, float] = {}
        for t in self.universe:
            if t not in monthly.columns:
                continue
            col = monthly[t].dropna()
            if len(col) < MIN_MONTHS:
                continue
            current = float(col.iloc[-1])
            ema_prev = float(col.iloc[:-1].ewm(alpha=ALPHA, adjust=False).mean().iloc[-1])
            abs_changes = col.diff().abs().dropna()
            sigma = float(abs_changes.ewm(alpha=ALPHA, adjust=False).mean().iloc[-1])
            if not (math.isfinite(current) and math.isfinite(ema_prev) and math.isfinite(sigma)):
                continue
            if sigma <= 0.0 or current <= 0.0:
                continue
            s = (current - ema_prev) / sigma
            vol = sigma / current
            directions[t] = 1.0 if s > 0 else (-1.0 if s < 0 else 0.0)
            inv_vols[t] = 1.0 / vol

        total = sum(inv_vols.values())
        if total <= 0.0 or not math.isfinite(total):
            return {}
        return {t: float(directions[t] * inv_vols[t] / total * GROSS) for t in inv_vols}

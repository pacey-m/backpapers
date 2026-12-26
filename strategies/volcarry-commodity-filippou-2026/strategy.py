"""Commodity carry that reverses on volatility surprises.

Paper: Filippou, I., Rapach, D. E., Taylor, M. and Zhou, G. (2026), "Economic
Fundamentals and Short-Run Exchange Rate Prediction: A Machine-Learning
Perspective", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109026103391
(The paper studies currencies. The commodity version is an extension of it.)

Rules (meta.json "rules"):
1. Universe: CL=F, BZ=F, NG=F, RB=F, HO=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F,
   LE=F and HE=F (front contracts, back-adjusted). Decide on the last session of
   each month.
2. Daily volatility: for each session and market take the absolute value of the
   daily log return of the back-adjusted close. Average these across all markets
   that have a return that day.
3. Monthly volatility: for each calendar month, average the daily cross-market
   values of that month. Use the latest 30 complete calendar months, the month
   ending on the decision date included.
4. Volatility surprise: fit by ordinary least squares, with an intercept, a
   first-order autoregression of monthly volatility on its previous value over
   these 30 months (29 pairs). Take the residual of the latest month and divide
   it by the sample standard deviation of the 29 residuals. Call this z.
5. Position multiplier: m = 1 - z, limited to the range -1 to +1.
6. Carry signal: read each market's annualised roll yield (front against next
   contract, positive = backwardation) on the decision date. Rank the markets
   that have both a roll yield and a price on that date.
7. Let N be the number of ranked markets and k = N // 3 (k = 4 when all 13 are
   available). The long basket is the k markets with the highest roll yield and
   the short basket is the k with the lowest.
8. Weights: each market in the long basket gets +m/k and each in the short
   basket gets -m/k. All other markets get 0.
9. If fewer than 6 markets can be ranked, or fewer than 30 complete months of
   volatility are available, hold no position. Weights are held until the next
   month-end.

Implementation notes
* A log return exists only where both back-adjusted prices are positive.
  Missing prices are not forward-filled.
* The first calendar month in the window is usually partial and is always
  dropped.
* The decision date's month counts as complete when the date is its last session.
  On the engine's forced initial decision (not a month-end) that month is
  incomplete and is left out.
* Markets are ranked once, from highest to lowest roll yield, with ties kept in
  universe order. The long basket is the top of that ranking and the short
  basket the bottom, so the two never overlap.
* If the residual standard deviation is zero or not finite, z = 0.
* A negative m reverses the baskets: high roll yield is sold, low is bought.
* lookback = 700 sessions (about 33 months) covers 30 complete months plus the
  partial first month.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_MONTHS = 30
MIN_MARKETS = 6
BASKET_DIVISOR = 3
MAX_MULTIPLIER = 1.0


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F",
        "LE=F", "HE=F",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        monthly = self._monthly_volatility(prices, ctx)
        if len(monthly) < VOL_MONTHS:
            return {}

        close = prices.iloc[-1]
        ranked = [
            t for t in self.universe
            if t in ctx.carry and np.isfinite(ctx.carry[t]) and np.isfinite(close[t])
        ]
        if len(ranked) < MIN_MARKETS:
            return {}

        z = self._surprise(monthly.iloc[-VOL_MONTHS:].to_numpy(dtype=float))
        multiplier = float(min(max(1.0 - z, -MAX_MULTIPLIER), MAX_MULTIPLIER))
        target = {t: 0.0 for t in self.universe}
        if multiplier == 0.0:
            return target

        # sorted() is stable, so equal roll yields stay in universe order.
        order = sorted(ranked, key=lambda t: -float(ctx.carry[t]))
        k = len(order) // BASKET_DIVISOR
        for t in order[:k]:
            target[t] = multiplier / k
        for t in order[-k:]:
            target[t] = -multiplier / k
        return target

    def _monthly_volatility(self, prices: pd.DataFrame, ctx: Context) -> pd.Series:
        """Monthly means of the cross-market average absolute daily log return."""
        positive = prices.where(prices > 0.0)
        log_returns = np.log(positive / positive.shift(1))
        daily = log_returns.abs().mean(axis=1).dropna()
        monthly = daily.groupby(daily.index.to_period("M")).mean()

        monthly = monthly[monthly.index > prices.index[0].to_period("M")]
        if not ctx.is_month_end:
            monthly = monthly[monthly.index < ctx.date.to_period("M")]
        return monthly

    def _surprise(self, vol: np.ndarray) -> float:
        """Latest AR(1) residual divided by the residuals' sample standard deviation."""
        previous = vol[:-1]
        current = vol[1:]
        centred = previous - previous.mean()
        sxx = float((centred ** 2).sum())
        slope = float((centred * (current - current.mean())).sum()) / sxx if sxx > 0.0 else 0.0
        intercept = current.mean() - slope * previous.mean()
        residuals = current - intercept - slope * previous
        spread = float(residuals.std(ddof=1))
        if not np.isfinite(spread) or spread <= 0.0:
            return 0.0
        return float(residuals[-1]) / spread

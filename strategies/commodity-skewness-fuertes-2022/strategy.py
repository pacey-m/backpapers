"""Commodity futures realised-skewness long-short.

Paper: Fuertes, A.-M., Liu, Z. and Tang, W. (2022), "Risk-neutral skewness and
commodity futures pricing", Journal of Futures Markets 42(4), 751-785.
doi:10.1002/fut.22308

Rules (meta.json "rules"):
1. Universe: the front contracts of 18 commodity futures: WTI crude (CL), heating
   oil (HO), RBOB gasoline (RB), natural gas (NG), gold (GC), silver (SI), corn
   (ZC), soybeans (ZS), soybean meal (ZM), soybean oil (ZL), wheat (ZW), cocoa
   (CJ), coffee (KT), sugar (YO), cotton (TT), live cattle (LE), lean hogs (HE)
   and feeder cattle (GF).
2. Decide once a week on Tuesday's close. If Tuesday is not a session, decide on
   the next session of that week. On every other day, make no change. Trades
   execute at the following session's close.
3. For each market, compute daily log returns of the front-contract series,
   ln(P_t / P_t-1), where each return compares prices of the same contract.
4. Signal: Pearson skewness of the latest 252 daily returns up to and including
   the decision date: SK = [(1/252) * sum((r - mean)^3)] / s^3, where s is the
   sample standard deviation with divisor 251. A market with fewer than 252
   returns is left out that week.
5. Rank the eligible markets by SK and form quartiles of k = floor(N/4) markets
   each, N being the number of eligible markets (k = 4 when all 18 are eligible).
   Go long the k markets with the lowest SK and short the k markets with the
   highest SK.
6. Fully collateralised, equal weights: each long gets +0.5/k of NAV and each
   short -0.5/k, so the long leg totals +50% and the short leg -50% of notional.
   All other markets get zero. Hold the positions until the next weekly decision.

Implementation notes
* The decision session is the first session of an ISO week that falls on Tuesday
  or later. Every other session returns None (no change), including the engine's
  forced initial decision if it is not such a session.
* The engine's continuous series are back-adjusted so that each return is a
  return of the contract held. Only returns are used, never price levels.
* A market also needs a price on the decision date to be eligible. Returns
  involving a missing or non-positive price are skipped.
* Ties in SK are broken by the order of the tickers in ``universe``.
* If fewer than four markets are eligible (k = 0), all weights are zero.
* lookback = 300 sessions leaves a margin above the 253 prices needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
TUESDAY = 1          # day_of_week: Monday = 0
QUANTILES = 4
LEG = 0.5            # notional of each leg as a fraction of NAV


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "HO=F", "RB=F", "NG=F", "GC=F", "SI=F",
        "ZC=F", "ZS=F", "ZM=F", "ZL=F", "ZW=F",
        "CJ=F", "KT=F", "YO=F", "TT=F",
        "LE=F", "HE=F", "GF=F",
    ]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if not self._is_decision_day(prices.index, ctx.date):
            return None

        # (skewness, position in universe, ticker): the position breaks ties.
        ranked: list[tuple[float, int, str]] = []
        for order, ticker in enumerate(self.universe):
            skew = self._skewness(prices[ticker])
            if skew is not None:
                ranked.append((skew, order, ticker))
        ranked.sort()

        target = {ticker: 0.0 for ticker in self.universe}
        k = len(ranked) // QUANTILES
        if k == 0:
            return target
        for _, _, ticker in ranked[:k]:
            target[ticker] = LEG / k
        for _, _, ticker in ranked[-k:]:
            target[ticker] = -LEG / k
        return target

    @staticmethod
    def _is_decision_day(sessions: pd.DatetimeIndex, date: pd.Timestamp) -> bool:
        """True on the first session of the week that is a Tuesday or later."""
        if date.day_of_week < TUESDAY:
            return False
        earlier = sessions[sessions < date]
        if len(earlier) == 0:
            return True
        previous = earlier[-1]
        same_week = tuple(previous.isocalendar())[:2] == tuple(date.isocalendar())[:2]
        return not (same_week and previous.day_of_week >= TUESDAY)

    @staticmethod
    def _skewness(series: pd.Series) -> float | None:
        """Pearson skewness of the latest WINDOW log returns, or None if not eligible."""
        valid = series.where(series > 0.0)
        if pd.isna(valid.iloc[-1]):
            return None
        returns = np.log(valid).diff().dropna().to_numpy(dtype=float)
        if len(returns) < WINDOW:
            return None
        returns = returns[-WINDOW:]
        std = float(returns.std(ddof=1))
        if not std > 0.0:
            return None
        third_moment = float(np.mean((returns - returns.mean()) ** 3))
        return third_moment / std ** 3

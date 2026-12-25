"""High-uncertainty momentum in commodity futures.

Paper: Zhang, X. F. (2006), "Information Uncertainty and Stock Returns",
The Journal of Finance 61(1), 105-137. doi:10.1111/j.1540-6261.2006.00831.x
(The paper studies US stocks; applying it to commodity futures is an extension.)

Rules (meta.json "rules"):
1. On the last session of each month t, consider all 23 commodity futures. All
   returns are computed from the back-adjusted front-contract daily closes.
2. A market is eligible if it has a close on the decision date (or within the
   previous 5 sessions), at least 53 weekly closes, and month-end closes for both
   month t-1 and month t-12. A weekly close is the last available daily close in
   each calendar week up to the decision date; the current week counts, with the
   decision-date close.
3. Uncertainty: for each eligible market, take the sample standard deviation of
   the latest 52 simple weekly returns.
4. Keep the more volatile half: sort eligible markets by this volatility and keep
   the top ceil(N/2), where N is the number of eligible markets (12 of 23).
5. Momentum signal: for each kept market, the month-end close of month t-1
   divided by the month-end close of month t-12, minus 1. This is an 11-month
   return that skips the latest month.
6. Rank the kept markets by the momentum signal. With K = number of kept markets
   and n = floor(K/3) (4 when K is 12), go long the n highest and short the n
   lowest.
7. Each long position has weight +1/n and each short position -1/n, giving 100%
   long and 100% short notional (gross exposure 2). All other markets have zero
   weight.
8. Hold until the next month-end, then recompute. If fewer than 12 markets are
   eligible, hold no positions.

Implementation notes
* Daily closes are forward-filled by at most 5 sessions. A market with no close
  on the decision date or in the 5 sessions before it is therefore ineligible.
* Weeks are Monday-to-Sunday calendar weeks. The month-end close is the last
  available close in the calendar month.
* Ties in volatility or momentum are broken by the order of the instruments list.
* Weights are multiplied by 0.999999 so that floating-point rounding cannot push
  gross exposure above 2.
* (The engine's one forced initial decision is not a month-end; months t-1 and
  t-12 are still counted from the decision date's month.)
* lookback = 300 sessions (about 14 months) covers 53 weekly closes and the
  month-end of t-12.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_STALE_SESSIONS = 5
WEEKLY_CLOSES = 53
MOMENTUM_START_MONTHS = 12
MOMENTUM_END_MONTHS = 1
MIN_ELIGIBLE = 12
ROUNDING_SCALE = 0.999999


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        filled = prices.ffill(limit=MAX_STALE_SESSIONS)
        weekly = filled.groupby(filled.index.to_period("W")).last()
        monthly = filled.groupby(filled.index.to_period("M")).last()

        month = ctx.date.to_period("M")
        start_month = month - MOMENTUM_START_MONTHS
        end_month = month - MOMENTUM_END_MONTHS
        if start_month not in monthly.index or end_month not in monthly.index:
            return flat

        # Both dicts are filled in instruments-list order, which breaks ties.
        volatility: dict[str, float] = {}
        momentum: dict[str, float] = {}
        for ticker in self.universe:
            if pd.isna(filled[ticker].iloc[-1]):
                continue
            closes = weekly[ticker].dropna()
            if len(closes) < WEEKLY_CLOSES:
                continue
            start = float(monthly.at[start_month, ticker])
            end = float(monthly.at[end_month, ticker])
            if not np.isfinite(start) or not np.isfinite(end) or start == 0.0:
                continue
            returns = closes.iloc[-WEEKLY_CLOSES:].pct_change().iloc[1:]
            vol = float(returns.std(ddof=1))
            if not np.isfinite(vol):
                continue
            volatility[ticker] = vol
            momentum[ticker] = end / start - 1.0

        if len(volatility) < MIN_ELIGIBLE:
            return flat

        by_volatility = sorted(volatility, key=lambda t: -volatility[t])
        kept = set(by_volatility[: math.ceil(len(volatility) / 2)])

        ranked = sorted(
            [t for t in self.universe if t in kept], key=lambda t: -momentum[t]
        )
        n = len(ranked) // 3
        size = ROUNDING_SCALE / n

        target = dict(flat)
        for ticker in ranked[:n]:
            target[ticker] = size
        for ticker in ranked[-n:]:
            target[ticker] = -size
        return target

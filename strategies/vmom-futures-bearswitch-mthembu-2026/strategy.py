"""Volatility-managed futures momentum with a bear-market switch.

Paper: Mthembu, S. (2026), "Six Remixed Anomalies, One Frozen Test:
Volatility-Managed Momentum with a Bear-Market Switch Survives; the Turn of the
Month Does Not", Zenodo. doi:10.5281/zenodo.24629009

Rules (meta.json "rules"):
1. The traded markets are CL=F, NG=F, GC=F, SI=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F,
   HE=F, ZF=F, ZN=F, ZB=F, 6E=F, 6J=F, 6B=F, 6A=F, 6C=F and 6S=F (our choice).
   ES=F is a signal only and always has weight 0. Decisions are taken on the
   last session of each month.
2. Momentum signal: each market's return from the month-end close 12 months
   before the formation month-end to the month-end close 1 month before it, so
   the latest month is skipped (our choice, the usual definition of the momentum
   factor). A market is eligible only if both closes exist.
3. Momentum factor: with N eligible markets, let k = round(0.3 x N) (6 when all
   19 are eligible). The long leg is the k markets with the highest signal,
   equally weighted and summing to +1. The short leg is the k with the lowest
   signal, equally weighted and summing to -1 (our choice).
4. Factor volatility: build the factor's daily returns over the last 126
   sessions up to the decision date. Each day uses the legs formed at the latest
   month-end before that day, and the return is the mean daily return of the
   long leg minus the mean daily return of the short leg. Volatility is
   sqrt(252 x mean of the squared daily returns) (the annualisation and
   zero-mean form are our choice).
5. Exposure to the factor L = min(1, 0.12 / volatility), reset at each
   month-end. The volatility target is the paper's 12%. The cap is 1 instead of
   the paper's 2, because one unit of the factor is already 200% gross.
6. Bear-market switch: if the ES=F return from the month-end close 24 months
   earlier to the current month-end close is negative, set L = 0 and hold
   nothing. ES=F stands for the market (our choice).
7. Target weights are L times the factor weights of the current month-end, so
   each long market gets +L / k and each short market -L / k. Gross exposure is
   2L, at most 2. All other markets and ES=F have weight 0.

Implementation notes
* A month-end close is the last available close of each calendar month in the
  window. The decision date's close stands for the current month-end (also at
  the engine's forced initial decision, which is not a month-end).
* Days in month m use the legs formed at the month-end of month m-1.
* k uses Python's round(). Ties in the ranking follow the order of the traded
  tickers as listed in rule 1.
* A day's leg return averages only the leg's markets with a valid return.
* All weights are zero if N < 4, if there are fewer than 126 daily factor
  returns, if there are fewer than 25 month-ends for ES=F, or if the volatility
  is zero or undefined.
* Weights are shrunk by a factor of 1 - 1e-12 so that floating-point rounding
  cannot push gross exposure above 2.
* lookback = 560 sessions covers the 25 month-ends needed for the bear switch.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = [
    "CL=F", "NG=F", "GC=F", "SI=F", "HG=F",
    "ZC=F", "ZS=F", "ZW=F", "LE=F", "HE=F",
    "ZF=F", "ZN=F", "ZB=F",
    "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F",
]
MARKET = "ES=F"

FORMATION_MONTHS = 12
SKIP_MONTHS = 1
LEG_FRACTION = 0.3
MIN_ELIGIBLE = 4
VOL_WINDOW = 126
ANNUALISATION = 252.0
TARGET_VOL = 0.12
MAX_EXPOSURE = 1.0
BEAR_MONTHS = 24
ROUNDING_GUARD = 1.0 - 1e-12


def form_legs(month_end: pd.DataFrame, i: int) -> tuple[list[str], list[str]] | None:
    """Long and short legs formed at month-end row ``i``, or None if unavailable."""
    if i < FORMATION_MONTHS:
        return None
    recent = month_end[TRADED].iloc[i - SKIP_MONTHS]
    past = month_end[TRADED].iloc[i - FORMATION_MONTHS]
    signal = recent / past - 1.0
    signal = signal[np.isfinite(signal)]
    if len(signal) < MIN_ELIGIBLE:
        return None
    k = int(round(LEG_FRACTION * len(signal)))
    ranked = signal.sort_values(ascending=False, kind="stable")
    return list(ranked.index[:k]), list(ranked.index[-k:])


def factor_volatility(prices: pd.DataFrame, month_end: pd.DataFrame) -> float | None:
    """Annualised zero-mean volatility of the unscaled factor, or None."""
    closes = prices[TRADED]
    returns = (closes / closes.shift(1) - 1.0).iloc[-VOL_WINDOW:]
    returns = returns.where(np.isfinite(returns))
    months = returns.index.to_period("M")

    pieces = []
    for month in months.unique():
        legs = form_legs(month_end, month_end.index.get_loc(month) - 1)
        if legs is None:
            continue
        longs, shorts = legs
        block = returns.loc[months == month]
        pieces.append(block[longs].mean(axis=1) - block[shorts].mean(axis=1))

    if not pieces:
        return None
    factor = pd.concat(pieces).dropna()
    if len(factor) < VOL_WINDOW:
        return None
    return math.sqrt(ANNUALISATION * float((factor ** 2).mean()))


class Strategy(BaseStrategy):
    universe = TRADED + [MARKET]
    rebalance = "M"
    lookback = 560

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        month_end = prices.groupby(prices.index.to_period("M")).last()

        # Bear-market switch on ES=F.
        if len(month_end) < BEAR_MONTHS + 1:
            return target
        market_now = float(month_end[MARKET].iloc[-1])
        market_then = float(month_end[MARKET].iloc[-(BEAR_MONTHS + 1)])
        if not (math.isfinite(market_now) and math.isfinite(market_then)) or market_then <= 0.0:
            return target
        if market_now / market_then - 1.0 < 0.0:
            return target

        legs = form_legs(month_end, len(month_end) - 1)
        if legs is None:
            return target

        vol = factor_volatility(prices, month_end)
        if vol is None or not math.isfinite(vol) or vol <= 0.0:
            return target

        exposure = min(MAX_EXPOSURE, TARGET_VOL / vol)
        longs, shorts = legs
        size = float(exposure / len(longs) * ROUNDING_GUARD)
        for ticker in longs:
            target[ticker] = size
        for ticker in shorts:
            target[ticker] = -size
        return target

"""Regime-gated momentum winners versus the market.

Paper: Dong, F. (2026), "Conditioning Factor Exposure on Economic Regimes:
Evidence from Momentum Investing", The Journal of Portfolio Management.
doi:10.3905/jpm.2026.087

Rules (meta.json "rules"):
1. Decide at each month-end session. All weights are fractions of NAV, and the
   position is always fully invested in either the winner basket or SPY. The
   VIX weight is always 0.
2. Momentum signal: for each current S&P 500 member, compute the return from
   the close 252 sessions ago to the close 21 sessions ago (12-1 momentum).
   Drop stocks with missing data in that window.
3. Winner basket: the top 10% of members by this signal (at least 20 names),
   equal weighted.
4. Regime gate is ON when both conditions hold: (a) the SPY close is above its
   200-session simple moving average; (b) the VIX close is below the median of
   its last 252 session closes.
5. If the gate is ON, set the weight to 1/N on each winner and 0 on SPY.
6. If the gate is OFF, set the SPY weight to 1.0 and every stock weight to 0.
7. Trades execute at the next session's close. No leverage and no shorts.

Implementation notes
* "252 sessions ago" is row -253 of the window and "21 sessions ago" is row
  -22; the decision date's close is row -1.
* "Missing data in that window": a stock is dropped if any of its closes from
  row -253 to row -22 is NaN (this also drops recent listings).
* Basket size is N = max(20, ceil(10% of the stocks with a valid signal)).
  Ties in the signal are broken by ticker (alphabetical).
* SPY and ^VIX are the extra columns; they are never part of the stock ranking
  and ^VIX never gets a weight.
* The VIX median includes the decision date's close (the last 252 closes).
* Fallbacks (from the extraction notes): if fewer than 20 members have a valid
  signal, or there is not enough history for the 200-session SMA, the
  252-session VIX median or the momentum window, hold SPY at 1.0.
* lookback = 260 sessions covers the 253 rows the momentum signal needs.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_START = 252      # sessions ago, start of the momentum window
MOM_END = 21         # sessions ago, end of the momentum window (skip month)
TOP_FRACTION = 0.10
MIN_NAMES = 20
SMA_WINDOW = 200
VIX_WINDOW = 252
MARKET = "SPY"
VIX = "^VIX"


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "^VIX"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        hold_market = {MARKET: 1.0}

        if len(prices) < MOM_START + 1:
            return hold_market

        spy = prices[MARKET].dropna()
        vix = prices[VIX].dropna()
        if len(spy) < SMA_WINDOW or len(vix) < VIX_WINDOW:
            return hold_market

        sma = float(spy.iloc[-SMA_WINDOW:].mean())
        vix_median = float(vix.iloc[-VIX_WINDOW:].median())
        gate_on = float(spy.iloc[-1]) > sma and float(vix.iloc[-1]) < vix_median
        if not gate_on:
            return hold_market

        stocks = prices.drop(columns=[MARKET, VIX])
        window = stocks.iloc[-(MOM_START + 1):-MOM_END]
        valid = window.columns[window.notna().all(axis=0)]
        start = window[valid].iloc[0]
        end = window[valid].iloc[-1]
        valid = valid[(start > 0).to_numpy()]
        momentum = end[valid] / start[valid] - 1.0

        if len(momentum) < MIN_NAMES:
            return hold_market

        n = max(MIN_NAMES, math.ceil(TOP_FRACTION * len(momentum)))
        ranked = pd.DataFrame({"ticker": momentum.index, "mom": momentum.to_numpy()})
        ranked = ranked.sort_values(["mom", "ticker"], ascending=[False, True])
        winners = list(ranked["ticker"].iloc[:n])

        w = 1.0 / len(winners)
        result: dict[str, float] = {t: float(w) for t in winners}
        result[MARKET] = 0.0
        return result

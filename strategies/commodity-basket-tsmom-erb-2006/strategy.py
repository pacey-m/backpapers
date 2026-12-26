"""Commodity basket 12-month trend: long or short the whole complex.

Paper: Erb, C. B. and Harvey, C. R. (2006), "The Strategic and Tactical Value of
Commodity Futures", Financial Analysts Journal 62(2), 69-97.
doi:10.2469/faj.v62.n2.4084

Rules (meta.json "rules"):
1. The basket holds 19 commodity futures: CL=F, BZ=F, NG=F, RB=F, HO=F, GC=F,
   SI=F, HG=F, PL=F, PA=F, ZC=F, ZS=F, ZW=F, KE=F, ZM=F, ZL=F, LE=F, HE=F, GF=F.
2. Decide once a month, on the last session of the month.
3. Take each market's month-end price as its last available back-adjusted close
   in each calendar month, using the current month-end and the 12 before it.
4. For each of the past 12 months, compute each market's simple return (month-end
   price divided by the previous month-end price, minus 1). The basket's return
   for that month is the equal-weighted average over the markets that have both
   month-end prices.
5. The signal is the compounded basket return over those 12 months: the product
   of (1 + monthly basket return), minus 1. The most recent month is included
   (no skip).
6. If the signal is above zero, go long every market that has a price on the
   decision date, each with weight +1/N, where N is the number of such markets.
   Otherwise, short every one of them with weight -1/N.
7. Gross notional exposure is therefore 100% of NAV, with no volatility scaling
   or leverage. Weights are reset to equal at every month-end.
8. If fewer than 13 month-ends of history are available, hold no position.

Implementation notes
* Month-end prices are the last non-missing close of each calendar month in the
  window. Nothing is forward-filled: a market with a whole month missing has no
  return for the months that need it, and the others are averaged.
* "A price on the decision date" means a non-missing value in the last row.
* The engine's one forced initial decision is not a month-end; there the latest
  close stands in for the current month-end.
* If some month has no market with a return, the 12-month history is incomplete
  and no position is held. A signal of exactly zero means short.
* lookback = 300 sessions (about 14 months) always contains 13 month-ends once
  enough history exists.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_MONTHS = 12


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()
        if len(month_end) < SIGNAL_MONTHS + 1:
            return {}
        month_end = month_end.iloc[-(SIGNAL_MONTHS + 1):]

        returns = (month_end / month_end.shift(1) - 1.0).iloc[1:]
        basket = returns.mean(axis=1)
        if basket.isna().any():
            return {}
        signal = float((1.0 + basket).prod() - 1.0)

        latest = prices.iloc[-1]
        tradable = [t for t in self.universe if pd.notna(latest[t])]
        if not tradable:
            return {}
        side = 1.0 if signal > 0.0 else -1.0
        weight = side / len(tradable)
        return {t: weight for t in tradable}

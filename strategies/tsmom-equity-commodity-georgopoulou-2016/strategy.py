"""Time-series momentum on equity-index and commodity futures (12-1).

Paper: Georgopoulou, A. and Wang, J. (2016), "The Trend Is Your Friend:
Time-Series Momentum Strategies across Equity and Commodity Markets",
Review of Finance 21(4), 1557-1592. doi:10.1093/rof/rfw048

Rules (meta.json "rules"):
1. Universe: equity sleeve ES=F, NQ=F, RTY=F, YM=F; commodity sleeve CL=F,
   BZ=F, NG=F, HO=F, RB=F, GC=F, SI=F, HG=F, PL=F, PA=F, ZC=F, ZS=F, ZW=F,
   LE=F, HE=F, KT=F, YO=F, CJ=F, TT=F. Instruments without enough history on
   a date are skipped.
2. At each month-end session, for each instrument compute the cumulative
   return from the close 252 sessions earlier to the close 21 sessions earlier
   (12 months back to 1 month back, skipping the latest month), using
   back-adjusted prices.
3. Signal is +1 if that return is positive, -1 if negative, 0 if unavailable.
4. Weights: the equity sleeve gets 50% of gross exposure and the commodity
   sleeve 50%. Within each sleeve, each available instrument has weight
   signal * 0.5 / N_sleeve. Total gross exposure is at most 1.
5. Hold until the next month-end, then recompute. The strategy is long and
   short; net exposure varies with the signals.

Implementation notes
* With the decision date's close at row -1, "the close 21 sessions earlier" is
  row -22 and "the close 252 sessions earlier" is row -253, so the return is
  close[-22] / close[-253] - 1. lookback = 300 leaves room for 253 rows.
* An instrument is "available" when both closes are finite and positive (a
  ratio of back-adjusted prices is meaningless otherwise). N_sleeve counts the
  available instruments in the sleeve; a sleeve with none gets weight 0.
  An exactly zero return gives signal 0 but still counts as available
  (simplest reading of rule 4), so gross exposure is at most 1.
* The engine's one forced initial decision is not a month-end; the same rule
  is applied there using the latest close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITY = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
COMMODITY = [
    "CL=F", "BZ=F", "NG=F", "HO=F", "RB=F", "GC=F", "SI=F", "HG=F", "PL=F",
    "PA=F", "ZC=F", "ZS=F", "ZW=F", "LE=F", "HE=F", "KT=F", "YO=F", "CJ=F",
    "TT=F",
]
LONG_LAG = 252   # sessions back for the start of the formation window
SKIP_LAG = 21    # sessions back for the end of the formation window
SLEEVE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = EQUITY + COMMODITY
    rebalance = "M"
    lookback = 300

    def _signals(self, prices: pd.DataFrame, tickers: list[str]) -> dict[str, float]:
        """Sign of the 12-1 return for each available ticker in the sleeve."""
        out: dict[str, float] = {}
        if len(prices) < LONG_LAG + 1:
            return out
        for t in tickers:
            if t not in prices.columns:
                continue
            p0 = float(prices[t].iloc[-(LONG_LAG + 1)])
            p1 = float(prices[t].iloc[-(SKIP_LAG + 1)])
            if not (math.isfinite(p0) and math.isfinite(p1)) or p0 <= 0.0 or p1 <= 0.0:
                continue
            ret = p1 / p0 - 1.0
            out[t] = 1.0 if ret > 0.0 else (-1.0 if ret < 0.0 else 0.0)
        return out

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        result = {t: 0.0 for t in self.universe}
        for sleeve in (EQUITY, COMMODITY):
            sig = self._signals(prices, sleeve)
            n = len(sig)
            if n == 0:
                continue
            for t, s in sig.items():
                result[t] = float(s * SLEEVE_GROSS / n)
        return result

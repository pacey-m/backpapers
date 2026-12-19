"""Monthly trend following on persistent markets (long memory by frequency).

Paper: Caporale, G. M., Gil-Alana, L. A. and Plastun, A. (2019), "Long memory
and data frequency in financial markets", Journal of Statistical Computation
and Simulation. doi:10.1080/00949655.2019.1599377

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, RTY=F, YM=F, CL=F, GC=F, SI=F, HG=F, NG=F, ZC=F,
   ZW=F, ZS=F.
2. At the last session of each month, compute each future's trailing
   252-session return from back-adjusted closes (close today / close 252
   sessions ago - 1).
3. If the return is positive, the signal is +1; if negative, -1; if exactly
   zero or there is not enough history, the weight is 0.
4. Weight each market signal / N, where N is the number of markets with a
   valid signal. Gross exposure is therefore 1 and the portfolio is long/short.
5. Hold until the next month-end rebalance. The portfolio is expected to be
   net short or flat in a market whenever its 12-month trend is negative,
   which should happen roughly 35-40% of the time per market.

Implementation notes
* "Close 252 sessions ago" is the row 252 sessions before the decision date,
  so 253 rows are needed; lookback = 260 leaves a margin.
* A market lacks a valid signal when it has fewer than 253 sessions in the
  window, a missing close at either end, or a non-positive price (a ratio of
  such back-adjusted levels is not a return). Such markets get weight 0.
* N counts markets with a non-zero signal (+1 or -1), which is the reading
  that makes gross exposure exactly 1 as rule 4 states. If no market has a
  non-zero signal, the portfolio is flat.
* The engine's forced first decision (not a month-end) uses the latest close
  in place of the month-end close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_SESSIONS = 252

UNIVERSE = [
    "ES=F", "NQ=F", "RTY=F", "YM=F",
    "CL=F", "GC=F", "SI=F", "HG=F",
    "NG=F", "ZC=F", "ZW=F", "ZS=F",
]


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        signals: dict[str, int] = {}
        if len(prices) > LOOKBACK_SESSIONS:
            now = prices.iloc[-1]
            past = prices.iloc[-1 - LOOKBACK_SESSIONS]
            for t in self.universe:
                if t not in prices.columns:
                    continue
                p_now = float(now[t])
                p_past = float(past[t])
                if not (math.isfinite(p_now) and math.isfinite(p_past)):
                    continue
                if p_now <= 0.0 or p_past <= 0.0:
                    continue
                ret = p_now / p_past - 1.0
                if ret > 0.0:
                    signals[t] = 1
                elif ret < 0.0:
                    signals[t] = -1

        n = len(signals)
        out = {t: 0.0 for t in self.universe}
        if n == 0:
            return out
        for t, s in signals.items():
            out[t] = float(s) / n
        return out

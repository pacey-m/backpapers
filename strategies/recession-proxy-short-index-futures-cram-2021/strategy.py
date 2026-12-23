"""Recession-proxy short on US equity index futures.

Paper: Gómez Cram, R. (2021), "Late to Recessions: Stocks and the Business
Cycle", The Journal of Finance. doi:10.1111/jofi.13100

Rules (meta.json "rules"):
1. At each month-end, compute for each of ES=F, NQ=F, RTY=F and YM=F the
   back-adjusted price series' 200-session simple moving average and its
   126-session return.
2. Define the proxy for the equity market as ES=F: it is ON if the ES=F close
   is below its 200-session simple moving average AND its 126-session return
   is negative.
3. If the proxy is ON, set the target weight of each of the four futures to
   -0.25 (total gross exposure 1.0).
4. If the proxy is OFF, set all weights to 0 (flat). Never go long.
5. Expected to be short only in bear-market phases, roughly 15-25% of months;
   flat otherwise.

Implementation notes
* Only the ES=F signal drives the decision (rule 2), so the SMA and return of
  NQ=F, RTY=F and YM=F from rule 1 are not needed and are not computed. This
  changes nothing in the weights.
* The 200-session SMA covers the last 200 closes including the decision date's
  close. The 126-session return is close[t] / close[t-126] - 1.
* Signals use back-adjusted prices (returns and a moving average only, no fixed
  levels), which the engine's futures data supports.
* If there are fewer than 200 sessions of ES=F history, or the signal is not
  finite, the strategy is flat.
* The engine's one forced initial decision is not a month-end; the latest
  close stands in for the month-end close there.
* lookback = 260 sessions, enough for the 200-session SMA and the 127 closes
  the 126-session return needs.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_WINDOW = 200
RETURN_WINDOW = 126
SHORT_WEIGHT = -0.25
PROXY = "ES=F"
TICKERS = ["ES=F", "NQ=F", "RTY=F", "YM=F"]


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        es = prices[PROXY].dropna()
        if len(es) < SMA_WINDOW or len(es) < RETURN_WINDOW + 1:
            return flat

        close = float(es.iloc[-1])
        sma = float(es.iloc[-SMA_WINDOW:].mean())
        past = float(es.iloc[-RETURN_WINDOW - 1])
        if not (math.isfinite(close) and math.isfinite(sma) and math.isfinite(past)) or past == 0.0:
            return flat
        ret = close / past - 1.0

        if close < sma and ret < 0.0:
            return {t: SHORT_WEIGHT for t in self.universe}
        return flat

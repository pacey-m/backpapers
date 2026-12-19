"""SMA 20/100 crossover long/short on commodity and Treasury futures.

Paper: de Souza, M. J. S., Ramos, D. G. F., Pena, M. G., Sobreiro, V. A. and
Kimura, H. (2018), "Examination of the profitability of technical analysis
based on moving average strategies in BRICS", Financial Innovation 4, 3.
doi:10.1186/s40854-018-0087-z
(Our extension of the paper's SMA crossover to futures; see meta.replication.)

Rules (meta.json "rules"):
1. Universe: CL=F, GC=F, HG=F, ZC=F, ZS=F, ZN=F, ZB=F (front contracts).
   Rebalance daily.
2. For each future, build a price index from the back-adjusted series by
   compounding its daily returns (index = cumulative product of 1 + daily
   return). Do not use raw price levels.
3. On each decision date, compute the 20-session simple moving average (SMA20)
   and the 100-session simple moving average (SMA100) of the index, both
   including the current day's close.
4. Signal: +1 (long) if SMA20 > SMA100, -1 (short) if SMA20 < SMA100. If SMA20
   equals SMA100 or there are fewer than 100 observations, the signal is 0.
5. Weights: each future gets signal / 7, so the sum of absolute weights is at
   most 1 and is exactly 1 when all seven have a signal. Do not rescale when
   some signals are 0; that capital stays in cash.
6. Trades execute at the next session's close per the engine. No stop-loss or
   profit target. The strategy is expected to be net long or short in each
   market at all times, with no flat periods.

Implementation notes
* The index starts at 1.0 on the first row of the window (the first return is
  taken as 0) and compounds the daily returns of the back-adjusted series.
  "Observations" are the non-missing index values in the window.
* The full target weight vector is returned every session (daily rebalance
  back to signal / 7), as rule 1 says "Rebalance daily".
* lookback = 700 sessions, as in the extraction notes; only the last 100 index
  values enter the signal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WINDOW = 20
LONG_WINDOW = 100
N_MARKETS = 7


class Strategy(BaseStrategy):
    universe = ["CL=F", "GC=F", "HG=F", "ZC=F", "ZS=F", "ZN=F", "ZB=F"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            series = prices[t].dropna() if t in prices.columns else pd.Series(dtype=float)
            if len(series) < LONG_WINDOW:
                out[t] = 0.0
                continue
            rets = series.pct_change().fillna(0.0)
            index = (1.0 + rets).cumprod()
            sma_short = float(index.iloc[-SHORT_WINDOW:].mean())
            sma_long = float(index.iloc[-LONG_WINDOW:].mean())
            if sma_short > sma_long:
                signal = 1.0
            elif sma_short < sma_long:
                signal = -1.0
            else:
                signal = 0.0
            out[t] = signal / N_MARKETS
        return out

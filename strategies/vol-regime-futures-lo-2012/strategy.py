"""Cross-asset volatility-regime switch in non-equity futures.

Paper: Lo, A. W. (2012), "Adaptive Markets and the New World Order (corrected
May 2012)", Financial Analysts Journal 68(2). doi:10.2469/faj.v68.n2.6
(The paper gives no trading rule for these markets; the rules below are the
assumptions listed in meta.json.)

Rules (meta.json "rules"):
1. Trade eight futures: ZN=F, CL=F, GC=F, HG=F, ZC=F, 6E=F, 6J=F and 6A=F.
   Decide on the last session of each week.
2. For each market, compute daily simple returns from the back-adjusted closes.
3. For each market and each session, compute realised volatility as the sample
   standard deviation of the last 21 daily returns. No annualisation is needed
   because only comparisons within the same market are used.
4. On the decision date, take the median of the last 504 daily values of that
   21-session volatility, including the current value.
5. If the current 21-session volatility is at or below that median, give the
   market a weight of +1/8 (long). If it is above the median, give it a weight
   of -1/8 (short).
6. A market without a full history of 504 volatility values (525 closes) gets a
   weight of 0. The other markets keep their 1/8 weight and are not scaled up.
7. Weights are notional exposure as a fraction of NAV, so gross exposure is at
   most 100%. Positions are reset to these weights at every weekly rebalance.

Implementation notes
* Each market's returns are computed on its own non-missing closes.
* The volatility is the sample standard deviation (ddof=1). A tie with the
  median counts as long.
* lookback = 540 sessions: the 525 closes the rules need, plus a small margin
  for missing closes in a column. Only the last 504 volatility values are used.
* All eight weights are returned on every decision date.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 21
MEDIAN_WINDOW = 504
SLICE = 1.0 / 8.0


class Strategy(BaseStrategy):
    universe = ["ZN=F", "CL=F", "GC=F", "HG=F", "ZC=F", "6E=F", "6J=F", "6A=F"]
    rebalance = "W"
    lookback = 540

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        targets: dict[str, float] = {}
        for ticker in self.universe:
            returns = prices[ticker].dropna().pct_change().dropna()
            vol = returns.rolling(VOL_WINDOW).std(ddof=1).dropna()
            if len(vol) < MEDIAN_WINDOW:
                targets[ticker] = 0.0
                continue
            recent = vol.iloc[-MEDIAN_WINDOW:]
            current = float(recent.iloc[-1])
            median = float(recent.median())
            targets[ticker] = SLICE if current <= median else -SLICE
        return targets

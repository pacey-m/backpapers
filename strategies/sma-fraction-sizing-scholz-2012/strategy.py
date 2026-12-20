"""Long/short SMA timing with small fixed-fraction position sizing.

Paper: Scholz, P. (2012), "Size matters! How position sizing determines risk
and return of technical timing strategies", working paper (EconStor).
https://www.econstor.eu/bitstream/10419/55526/1/685609758.pdf

Rules (meta.json "rules"):
1. Universe: ES=F, NQ=F, ZN=F, ZB=F, GC=F, CL=F, 6E=F, HG=F.
2. Each trading day, for each future compute the 200-session simple moving
   average of the back-adjusted close, using the latest close and the 199
   before it. Because prices are back-adjusted, use the ratio of close to its
   average only as the sign test; if the back-adjusted level is non-positive,
   use the sign of the 200-day cumulative return instead.
3. If close > SMA200, the target weight is +0.20 of NAV; if close < SMA200, the
   target weight is -0.20 of NAV. Gross exposure is therefore 1.6 and never
   exceeds 2.
4. Weights are recomputed daily from the signal. Trades execute at the next
   session's close. The strategy is always in a position (long or short) in
   every market once 200 sessions of history exist; before that, hold no
   position.
5. No stops, no volatility scaling. The fraction 0.20 of NAV per market is
   fixed and applied to current NAV (relative sizing).

Implementation notes
* The sign test is close / SMA200 - 1 over the last 200 non-missing closes.
* "Back-adjusted level is non-positive" is read as: any close in the 200-session
  window is <= 0. In that case the signal is the sign of the change in the
  back-adjusted price over the last 200 sessions (latest close minus the close
  200 sessions earlier). A level difference is unaffected by an additive
  back-adjustment, and its sign equals the sign of the 200-day return. If the
  201st close needed for this is unavailable, the market holds no position.
* A market with fewer than 200 closes holds no position (weight 0). An exact tie
  (close == SMA200, or a zero 200-day change) also gives weight 0; the rules do
  not cover it.
* Target weights are returned every session, so positions are re-based to
  +/-0.20 of current NAV daily (rule 5), as the rules specify.
* lookback = 260 sessions comfortably covers the 201 closes needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_WINDOW = 200
FRACTION = 0.20


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "ZN=F", "ZB=F", "GC=F", "CL=F", "6E=F", "HG=F"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {}
        for t in self.universe:
            out[t] = FRACTION * self._signal(prices[t].dropna()) if t in prices.columns else 0.0
        return out

    @staticmethod
    def _signal(series: pd.Series) -> float:
        if len(series) < SMA_WINDOW:
            return 0.0
        window = series.iloc[-SMA_WINDOW:]
        close = float(window.iloc[-1])
        if float(window.min()) > 0.0:
            ratio = close / float(window.mean()) - 1.0
        else:
            if len(series) < SMA_WINDOW + 1:
                return 0.0
            ratio = close - float(series.iloc[-SMA_WINDOW - 1])
        if ratio > 0.0:
            return 1.0
        if ratio < 0.0:
            return -1.0
        return 0.0

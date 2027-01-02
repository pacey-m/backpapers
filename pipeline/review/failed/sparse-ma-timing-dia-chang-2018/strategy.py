"""800-day moving average timing on the Dow.

Paper: Chang, C.-L., Ilomäki, J., Laurila, H. and McAleer, M. J. (2018), "Long
Run Returns Predictability and Volatility with Moving Averages", Risks 6(4),
105. doi:10.3390/risks6040105

Rules (meta.json "rules"):
1. The signal uses daily closing values of the Dow Jones Industrial Average
   (^DJI, signal only, weight always 0). The position is held in DIA (the Dow)
   or BIL (Treasury bills).
2. At each session's close, compute the simple average of the last 800 daily
   ^DJI closes, including that day's close, with every trading day counted. Hold
   no position until 800 closes are available.
3. If that day's ^DJI close is above the 800-session average, the target is 100%
   DIA and 0% BIL. Otherwise (including an exact tie, our choice) the target is
   100% BIL and 0% DIA.
4. Check the signal every session. A change of position is traded at the next
   session's close.
5. All capital is always in one of the two assets, with no short positions,
   leverage, stops or other filters. The paper's figures imply that the rule is
   out of stocks roughly a third of the time.

Implementation notes
* Missing ^DJI values are dropped before counting and averaging. With fewer than
  800 closes, all weights are zero.
* The engine's execution at the next session's close gives the timing of rule 4,
  so no extra lag is added.
* When the target asset is already the only position, ``weights`` returns None,
  so nothing is traded until the signal changes.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "^DJI"
RISK_ASSET = "DIA"
SAFE_ASSET = "BIL"
WINDOW = 800


class Strategy(BaseStrategy):
    universe = ["^DJI", "DIA", "BIL"]
    rebalance = "D"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[SIGNAL].dropna()
        if len(closes) < WINDOW:
            return {SIGNAL: 0.0, RISK_ASSET: 0.0, SAFE_ASSET: 0.0}

        average = float(closes.iloc[-WINDOW:].mean())
        if float(closes.iloc[-1]) > average:
            target, other = RISK_ASSET, SAFE_ASSET
        else:
            target, other = SAFE_ASSET, RISK_ASSET

        if target in ctx.holdings and other not in ctx.holdings:
            return None
        return {target: 1.0, other: 0.0}

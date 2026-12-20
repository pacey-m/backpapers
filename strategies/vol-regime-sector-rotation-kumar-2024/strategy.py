"""Volatility-regime defensive/cyclical sector rotation.

Paper: Kumar, K. (2024), "How Volatility Regimes Affect Sector Rotation
Strategies", International Journal of Technology Management and Humanities.
https://ijtmh.com/index.php/ijtmh/article/view/171

Rules (meta.json "rules"):
1. Signal: the VIX close on the decision date and its rolling percentile rank
   over the past 500 sessions of available history (use all history if less
   than 500 sessions, minimum 250).
2. Regime: low if the percentile rank is at or below 33%, high if at or above
   67%, otherwise moderate.
3. Decide on the last session of each week and trade at the next close.
4. Low regime: long XLK and XLY at +0.25 each, short XLU and XLP at -0.25 each
   (gross 1.0).
5. High regime: long XLU and XLP at +0.25 each, short XLK and XLY at -0.25 each.
6. Moderate regime: all weights 0 (cash).
7. The VIX weight is always 0.

Implementation notes
* Percentile rank = fraction of the trailing window of VIX closes (today
  included) that are <= today's close. The window is the last 500 valid VIX
  closes in ``prices`` (lookback = 500), or all of them if fewer.
* With fewer than 250 valid VIX closes the strategy holds cash.
* Every weekly decision returns the regime's target weights, so positions are
  reset to +/-0.25 each week (the rules give target weights, not entry/exit
  signals). The engine's forced first decision is not a week-end; the rule is
  applied there in the same way.
* ^VIX is a signal only and always gets weight 0.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

VIX = "^VIX"
WINDOW = 500
MIN_OBS = 250
LOW_PCT = 0.33
HIGH_PCT = 0.67
LEG = 0.25
CYCLICAL = ["XLK", "XLY"]
DEFENSIVE = ["XLU", "XLP"]


class Strategy(BaseStrategy):
    universe = ["XLU", "XLP", "XLK", "XLY", "^VIX"]
    rebalance = "W"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        vix = prices[VIX].dropna().iloc[-WINDOW:]
        if len(vix) < MIN_OBS:
            return out
        today = float(vix.iloc[-1])
        rank = float((vix <= today).mean())
        if rank <= LOW_PCT:
            longs, shorts = CYCLICAL, DEFENSIVE
        elif rank >= HIGH_PCT:
            longs, shorts = DEFENSIVE, CYCLICAL
        else:
            return out
        for t in longs:
            out[t] = LEG
        for t in shorts:
            out[t] = -LEG
        return out

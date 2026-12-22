"""Long-run price deviation value proxy, country ETF long-short.

Paper: Engsted, T., Pedersen, T. Q. and Tanggaard, C. (2011), "The Log-Linear
Return Approximation, Bubbles, and Predictability", Journal of Financial and
Quantitative Analysis. doi:10.1017/s0022109012000191

Rules (meta.json "rules"):
1. At each month-end, for each ETF compute the ratio of its adjusted close to
   the simple average of its adjusted closes over the last 650 sessions.
2. Take the log of this ratio as the valuation score; a low score means cheap.
3. Rank the ETFs by score on the decision date.
4. Go long the 4 ETFs with the lowest scores, each at +12.5% of NAV.
5. Go short the 4 ETFs with the highest scores, each at -12.5% of NAV.
6. All other ETFs have weight 0. Gross exposure is 100% and net exposure is 0.
7. Rebalance monthly; trades execute at the next session's close.
8. Skip any ETF that lacks the full 650 sessions of history.

Implementation notes
* The 650-session average uses exactly the last 650 closes, including the
  decision date's close (lookback = 650).
* An ETF is valid only if all 650 closes are present, finite and positive;
  others are skipped. If fewer than 8 ETFs are valid, no positions are held.
* Ties in the score are broken by ticker name (alphabetical) so the result is
  deterministic.
* The engine's forced first decision (not a month-end) uses the latest close
  as the decision-date close, like any other decision.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 650
N_SIDE = 4
LEG_WEIGHT = 0.125


class Strategy(BaseStrategy):
    universe = [
        "EWJ", "EWG", "EWU", "EWC", "EWA", "EWQ", "EWI", "EWP", "EWS",
        "EWH", "EWY", "EWT", "EWZ", "EWW", "EZA", "EWL", "EWD",
    ]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-WINDOW:]
        if len(window) < WINDOW:
            return {}

        scores: list[tuple[float, str]] = []
        for t in self.universe:
            if t not in window.columns:
                continue
            col = window[t].to_numpy(dtype=float)
            if not np.all(np.isfinite(col)) or np.any(col <= 0.0):
                continue
            ratio = col[-1] / float(col.mean())
            if not (ratio > 0.0 and math.isfinite(ratio)):
                continue
            scores.append((math.log(ratio), t))

        if len(scores) < 2 * N_SIDE:
            return {}

        cheap = sorted(scores, key=lambda x: (x[0], x[1]))[:N_SIDE]
        rich = sorted(scores, key=lambda x: (-x[0], x[1]))[:N_SIDE]

        out: dict[str, float] = {}
        for _, t in cheap:
            out[t] = LEG_WEIGHT
        for _, t in rich:
            out[t] = -LEG_WEIGHT
        return out

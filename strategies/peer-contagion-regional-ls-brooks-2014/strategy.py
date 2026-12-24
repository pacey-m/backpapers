"""Regional peer contagion long-short on country ETFs.

Paper: Brooks, S. M., Coutinho da Cunha, R. and Mosley, L. (2014),
"Categories, Creditworthiness, and Contagion: How Investors' Shortcuts Affect
Sovereign Debt Markets", International Studies Quarterly.
doi:10.1111/isqu.12173

Rules (meta.json "rules"):
1. Regions: LatAm = EWZ, EWW, ECH, EPU; Asia = EWY, EWT, EWH, EWS, INDA, EWM,
   THD, EIDO; Europe = EWG, EWU, EWQ, EWI, EWP, EWL, EWD.
2. Decide on the last session of each week. For each ETF, compute its
   5-session total return, using adjusted closes.
3. For each ETF, the peer signal is the equal-weighted average 5-session return
   of the other ETFs in its own region, excluding itself.
4. Rank all 19 ETFs by the peer signal. Go long the top 5 at +0.10 each and
   short the bottom 5 at -0.10 each, so gross exposure is 1.0 and the book is
   dollar-neutral.
5. All other ETFs get weight 0. Trades execute at the next close under the
   standard engine convention.

Implementation notes
* 5-session return = close[t] / close[t-5] - 1 (6 rows of prices).
* An ETF without a valid 5-session return (missing data) is dropped from the
  ranking and from its peers' averages (extraction-step note). An ETF with no
  valid peer left in its region has no signal and is not ranked.
* Ties in the peer signal are broken by ticker (alphabetical) so the result is
  deterministic.
* If fewer than 10 ETFs have a signal, the book cannot hold 5 longs and 5
  shorts; the simplest reading is to hold nothing (all cash) that week.
  The engine normally guarantees full data, so this should not occur.
* The engine's forced first decision is not a week-end; the same rule is
  applied there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

REGIONS: dict[str, list[str]] = {
    "LatAm": ["EWZ", "EWW", "ECH", "EPU"],
    "Asia": ["EWY", "EWT", "EWH", "EWS", "INDA", "EWM", "THD", "EIDO"],
    "Europe": ["EWG", "EWU", "EWQ", "EWI", "EWP", "EWL", "EWD"],
}
RET_SESSIONS = 5
N_SIDE = 5
LEG_WEIGHT = 0.10


class Strategy(BaseStrategy):
    universe = [
        "EWZ", "EWW", "ECH", "EPU",
        "EWY", "EWT", "EWH", "EWS", "INDA", "EWM", "THD", "EIDO",
        "EWG", "EWU", "EWQ", "EWI", "EWP", "EWL", "EWD",
    ]
    rebalance = "W"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < RET_SESSIONS + 1:
            return out

        last = prices.iloc[-1]
        base = prices.iloc[-1 - RET_SESSIONS]
        rets: dict[str, float] = {}
        for t in self.universe:
            if t not in prices.columns:
                continue
            p1, p0 = float(last[t]), float(base[t])
            if math.isfinite(p1) and math.isfinite(p0) and p0 > 0.0:
                rets[t] = p1 / p0 - 1.0

        signals: dict[str, float] = {}
        for members in REGIONS.values():
            valid = [t for t in members if t in rets]
            total = sum(rets[t] for t in valid)
            for t in valid:
                n_peers = len(valid) - 1
                if n_peers >= 1:
                    signals[t] = (total - rets[t]) / n_peers

        if len(signals) < 2 * N_SIDE:
            return out

        ranked = sorted(signals, key=lambda t: (-signals[t], t))
        for t in ranked[:N_SIDE]:
            out[t] = LEG_WEIGHT
        for t in ranked[-N_SIDE:]:
            out[t] = -LEG_WEIGHT
        return out

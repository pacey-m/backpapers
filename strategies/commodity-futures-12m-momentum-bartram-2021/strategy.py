"""Commodity futures 12-month cross-sectional momentum (long-short thirds).

Paper: Bartram, S. M., Lohre, H., Pope, P. F. and Ranganathan, A. (2021),
"Navigating the Factor Zoo Around the World: An Institutional Investor
Perspective", Journal of Business Economics 91, 655-703.
doi:10.1007/s11573-021-01035-y

Rules (meta.json "rules"):
1. Universe: the 20 front-month futures in the instrument list (CL, BZ, NG, RB,
   HO, GC, SI, HG, PL, ZC, ZS, ZW, KE, LE, HE, GF, KT, YO, CJ, TT). Use only
   markets with a valid price on the decision date and at least 253 sessions of
   history.
2. Decision date: the last NYSE session of each month. Trades execute at the
   next session's close, per the engine.
3. Signal: for each future, the 12-month return, computed as
   price(t) / price(t-252 sessions) - 1 on the back-adjusted close. Use a ratio
   only, never a price level.
4. Rank the futures by this return. Let n = number of eligible futures and
   k = round(n/3). Go long the top k and short the bottom k.
5. Weights: each long gets +0.5/k and each short gets -0.5/k. Gross exposure is
   1.0, with net exposure 0 (dollar-neutral). All other markets get weight 0.
6. Hold until the next monthly rebalance and then re-rank. The strategy is
   always invested, long and short.

Implementation notes
* "At least 253 sessions of history" is read as: the window holds at least 253
  rows and the market has a valid, positive price both at t (last row) and at
  t-252 sessions (row -253). Markets failing this are skipped.
* Ties in the 12-month return are broken deterministically by ticker name.
* n/3 never has a fractional part of exactly 0.5, so round() is unambiguous.
  If k = 0 (fewer than 2 eligible markets) the strategy holds nothing.
* The engine's one forced initial decision is not a month-end; the same rule is
  applied on that date using its latest close.
* lookback = 300 sessions comfortably holds the 253 rows the signal needs.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_SESSIONS = 252
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MOM_SESSIONS + 1:
            return {}
        now = prices.iloc[-1]
        past = prices.iloc[-(MOM_SESSIONS + 1)]

        signals: list[tuple[str, float]] = []
        for t in self.universe:
            if t not in prices.columns:
                continue
            p1, p0 = float(now[t]), float(past[t])
            if not (math.isfinite(p1) and math.isfinite(p0)) or p0 <= 0.0 or p1 <= 0.0:
                continue
            signals.append((t, p1 / p0 - 1.0))

        n = len(signals)
        k = int(round(n / 3))
        if k == 0:
            return {}

        ranked = sorted(signals, key=lambda x: (-x[1], x[0]))
        out = {t: 0.0 for t in self.universe}
        for t, _ in ranked[:k]:
            out[t] = SIDE_GROSS / k
        for t, _ in ranked[-k:]:
            out[t] = -SIDE_GROSS / k
        return out

"""Z-score value and momentum tactical asset allocation.

Paper: Wang, P. and Kochard, L. (2012), "Using a Z-score Approach to Combine
Value and Momentum in Tactical Asset Allocation", The Journal of Wealth
Management. doi:10.3905/jwm.2012.15.1.052

Rules (meta.json "rules"):
1. At each month-end, using daily adjusted closes, compute for each of the 10
   ETFs a value proxy: V = -(ln(P_t) - mean of ln(P) over the previous 500
   sessions) / std of ln(P) over the same 500 sessions (a Z-score of price
   against its own history; low price relative to history = cheap = high V).
2. Compute momentum M = 12-month return skipping the latest month:
   P(t-21)/P(t-252)-1. Convert M into a cross-sectional Z-score across the 10
   ETFs; also Z-score V across the 10 ETFs.
3. Absolute-momentum adjustment: if an ETF's own 12-month return is negative,
   the weight on momentum in its combined score is halved (0.25 momentum,
   0.75 value); otherwise equal weights 0.5/0.5. Combined score
   S = w_m*Z(M) + w_v*Z(V).
4. Go long the 4 ETFs with the highest S at 25% each and short the 4 with the
   lowest S at 25% each (gross 200%, net 0). Remaining two ETFs get zero weight.
5. Rebalance monthly at month-end close; hold until the next month-end.

Implementation notes
* The last row of ``prices`` is t. "The previous 500 sessions" is read as the
  500 sessions before t (t excluded), so 501 rows are needed; with fewer rows
  the strategy returns None (no decision). The time-series std uses ddof=1.
  If an ETF's 500-session std is 0, its V is set to 0.
* P(t-21) is ``iloc[-22]`` and P(t-252) is ``iloc[-253]``.
* "Own 12-month return" in rule 3 is read as M itself (the same 12-month
  return, skipping the latest month), the simplest reading.
* Cross-sectional Z-scores use the sample std (ddof=1); if it is 0 the
  Z-scores are 0.
* Ties in S are broken by ticker name (alphabetical) for determinism.
* The engine's forced first decision is not a month-end; the latest close
  stands in for the month-end close there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VALUE_WINDOW = 500
MOM_SKIP = 21
MOM_LOOKBACK = 252
N_SIDE = 4
SIDE_WEIGHT = 0.25
W_MOM, W_VAL = 0.5, 0.5
W_MOM_NEG, W_VAL_NEG = 0.25, 0.75


def _cross_z(x: pd.Series) -> pd.Series:
    sd = float(x.std(ddof=1))
    if not np.isfinite(sd) or sd == 0.0:
        return pd.Series(0.0, index=x.index)
    return (x - x.mean()) / sd


class Strategy(BaseStrategy):
    universe = ["SPY", "EFA", "EEM", "TLT", "IEF", "LQD", "HYG", "VNQ", "DBC", "GLD"]
    rebalance = "M"
    lookback = 520

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        px = prices[self.universe]
        if len(px) < VALUE_WINDOW + 1:
            return None

        logp = np.log(px)
        hist = logp.iloc[-(VALUE_WINDOW + 1):-1]
        mu = hist.mean()
        sd = hist.std(ddof=1)
        value = (-(logp.iloc[-1] - mu) / sd.where(sd > 0)).fillna(0.0)

        mom = (px.iloc[-(MOM_SKIP + 1)] / px.iloc[-(MOM_LOOKBACK + 1)] - 1.0).fillna(0.0)

        z_m = _cross_z(mom)
        z_v = _cross_z(value)
        neg = mom < 0
        w_m = pd.Series(np.where(neg, W_MOM_NEG, W_MOM), index=mom.index)
        w_v = pd.Series(np.where(neg, W_VAL_NEG, W_VAL), index=mom.index)
        score = w_m * z_m + w_v * z_v

        ranked = pd.DataFrame({"s": score.astype(float), "t": score.index})
        ranked = ranked.sort_values(["s", "t"], ascending=[False, True])
        order = list(ranked["t"])
        longs = order[:N_SIDE]
        shorts = order[-N_SIDE:]

        out = {t: 0.0 for t in self.universe}
        for t in longs:
            out[t] = SIDE_WEIGHT
        for t in shorts:
            out[t] = -SIDE_WEIGHT
        return out

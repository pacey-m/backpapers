"""Cross-sectional factor momentum with style ETF spreads.

Paper: Arnott, R. D., Kalesnik, V. and Linnainmaa, J. T. (2023), "Factor
Momentum", Review of Financial Studies. doi:10.1093/rfs/hhad006

Rules (meta.json "rules"):
1. Define five factor spreads, each a long ETF minus a short ETF:
   SMB = IWM minus SPY; HML = IWD minus IWF; MOM = MTUM minus SPY;
   QUAL = QUAL minus SPY; LVOL = USMV minus SPY.
2. At each month-end, compute each factor's trailing return as (long ETF's
   252-session adjusted-close return) minus (short ETF's 252-session return).
3. Rank the five factors by that trailing return. Set the raw score to rank
   minus the average rank (ranks 1 to 5, so the scores are -2, -1, 0, 1, 2).
4. Factor weight w_f = score / sum of absolute scores. Factors with a positive
   score are held long and those with a negative score are held short, so the
   sum of absolute factor weights is 1.
5. Convert to ETF weights: for factor f, add +w_f to its long ETF and -w_f to
   its short ETF. Net the weights per ETF, so SPY absorbs the offsetting legs.
   Gross exposure is at most 2 and net exposure is close to zero.
6. Hold until the next month-end rebalance. Trades execute at the next
   session's close. No cash interest is assumed.
7. Skip the month if any ETF lacks 253 sessions of history.

Implementation notes
* Trailing returns are simple returns: close(t) / close(t - 252 sessions) - 1,
  which needs 253 rows. lookback = 300 leaves room.
* Ties in the trailing return get average ranks (pandas method="average").
  The average rank is then always 3. If all five factors tie, every score is
  zero and the portfolio is flat.
* "Skip the month" is read as "no change": return None, so existing positions
  are kept untouched until the next month-end.
* The engine's forced first decision is not a month-end; it uses the latest
  close as the current month-end close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 252
FACTORS = {
    "SMB": ("IWM", "SPY"),
    "HML": ("IWD", "IWF"),
    "MOM": ("MTUM", "SPY"),
    "QUAL": ("QUAL", "SPY"),
    "LVOL": ("USMV", "SPY"),
}


class Strategy(BaseStrategy):
    universe = ["SPY", "IWM", "IWD", "IWF", "MTUM", "QUAL", "USMV"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        window = prices[self.universe].iloc[-(FORMATION + 1):]
        if len(window) < FORMATION + 1 or window.isna().to_numpy().any():
            return None
        if (window.iloc[0] <= 0).any():
            return None

        etf_ret = window.iloc[-1] / window.iloc[0] - 1.0
        factor_ret = pd.Series(
            {f: float(etf_ret[lng] - etf_ret[sht]) for f, (lng, sht) in FACTORS.items()}
        )
        ranks = factor_ret.rank(method="average")
        scores = ranks - ranks.mean()
        total = float(scores.abs().sum())

        out = {t: 0.0 for t in self.universe}
        if total <= 0.0:
            return out
        for f, (lng, sht) in FACTORS.items():
            w_f = float(scores[f]) / total
            out[lng] += w_f
            out[sht] -= w_f
        return {t: float(w) for t, w in out.items()}

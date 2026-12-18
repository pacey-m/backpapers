"""Country ETF momentum long-short, flat in January.

Paper: Zaremba, A. (2015), "The January seasonality and the performance of
country-level value and momentum strategies", Copernican Journal of Finance &
Accounting 4(2), 195-209. doi:10.12775/cjfa.2015.024

Rules (meta.json "rules"):
1. Universe: the 24 country ETFs listed in instruments.
2. At each month-end session compute each ETF's momentum as
   close(t-21 sessions) / close(t-252 sessions) - 1. This is the 12-month
   return skipping the most recent month.
3. Rank ETFs by momentum. Long the top 20% (round to 5 ETFs of 24) at equal
   weight, with total long weight +0.5. Short the bottom 20% (5 ETFs) at equal
   weight, with total short weight -0.5. All other ETFs get weight 0.
4. January filter: at the December month-end decision, set all weights to 0,
   so the portfolio is flat during January (trades fill at the next close).
   At the January month-end decision, resume the normal ranking and positions.
5. The strategy is expected to be out of the market about 1 month in 12, and
   is market-neutral otherwise.

Implementation notes
* With t the last row of ``prices``, close(t-21) is ``iloc[-22]`` and
  close(t-252) is ``iloc[-253]``; lookback = 300 leaves room for that.
* The January filter applies to any decision dated in December. With monthly
  rebalancing that is the December month-end; the engine's one forced initial
  decision (two sessions before OOS_START, in late December) stands in for it,
  so the portfolio is also flat during the first January.
* ETFs without a valid momentum value are skipped; the side size is
  round(20% of the N ranked ETFs) (half rounds up), at least 1 per side. With
  fewer than 2 ranked ETFs the portfolio is flat.
* Ties in momentum are broken by ticker (alphabetical) for determinism.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SKIP = 21
FORMATION = 252
QUANTILE = 0.20
LONG_TOTAL = 0.5
SHORT_TOTAL = -0.5
FLAT_MONTH = 12  # December decision -> flat during January


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EWJ", "EWG", "EWU", "EWC", "EWA", "EWH", "EWS", "EWT", "EWY",
        "EWZ", "EWW", "EWQ", "EWI", "EWP", "EWL", "EWD", "EWN", "EWK", "EZA",
        "EWM", "THD", "TUR", "EPOL",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if ctx.date.month == FLAT_MONTH or len(prices) < FORMATION + 1:
            return flat

        recent = prices.iloc[-(SKIP + 1)]
        past = prices.iloc[-(FORMATION + 1)]
        mom = (recent / past - 1.0).replace([float("inf"), float("-inf")], float("nan"))
        mom = mom[(past > 0)].dropna()

        n = len(mom)
        if n < 2:
            return flat
        k = max(1, int(math.floor(QUANTILE * n + 0.5)))
        k = min(k, n // 2)

        ranked = sorted(mom.items(), key=lambda kv: (-float(kv[1]), kv[0]))
        longs = [t for t, _ in ranked[:k]]
        shorts = [t for t, _ in ranked[-k:]]

        out = dict(flat)
        for t in longs:
            out[t] = LONG_TOTAL / k
        for t in shorts:
            out[t] = SHORT_TOTAL / k
        return {t: float(w) for t, w in out.items()}

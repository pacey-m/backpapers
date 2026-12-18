"""Currency value via long-horizon spot reversal (G10 proxy).

Paper: Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2017),
"Currency Value", Review of Financial Studies 30(2), 416-441.
doi:10.1093/rfs/hhw067

Rules (meta.json "rules"):
1. Universe: the nine USD pairs EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY,
   USD_CHF, USD_CAD, USD_NOK, USD_SEK. Each pair is one 'foreign currency' j
   against USD.
2. At each month-end (last session of the month), compute for each currency the
   log change of its USD value over the past 690 weekday sessions. For BASE_USD
   pairs (EUR, GBP, AUD, NZD) this is ln(P_t/P_{t-690}). For USD_BASE pairs
   (JPY, CHF, CAD, NOK, SEK) it is the negative of that, -ln(P_t/P_{t-690}).
3. The value signal for currency j is the negative of that change: currencies
   that depreciated most against USD get the highest value score.
4. Rank the nine signals (1 = lowest, 9 = highest). Raw weight
   w_j = rank_j minus the mean rank. Scale all weights so the sum of absolute
   weights equals 1.0.
5. Map weights to pairs: for BASE_USD pairs the pair weight is w_j. For USD_BASE
   pairs the pair weight is -w_j, because long the foreign currency means short
   the pair.
6. Hold until the next month-end, then recompute. The strategy is always fully
   invested long-short and dollar-neutral in the cross-section. Positions need
   no cash, and carry accrues through the engine's rollover.

Implementation notes
* lookback = 691 weekday rows, so P_{t-690} is the row 691 from the end and
  P_t the decision date's close (the last row).
* Ties in the signal are broken by universe order (a stable sort, equivalent
  to rank method "first").
* If fewer than 691 rows are available, or any needed price is missing or
  non-positive, the strategy holds nothing (returns all-zero weights).
* The engine's forced first decision is not a month-end; the latest close is
  used as P_t there, as on any other decision date.
* Only two rows are read and the computation is plain numpy, so each call is
  fast.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZON = 690
GROSS = 1.0
BASE_USD = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
USD_BASE = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
UNIVERSE = BASE_USD + USD_BASE
SIGN = np.array([1.0] * len(BASE_USD) + [-1.0] * len(USD_BASE))


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "M"
    lookback = HORIZON + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in UNIVERSE}
        n = len(prices)
        if n < HORIZON + 1:
            return flat
        cols = list(prices.columns)
        if any(t not in cols for t in UNIVERSE):
            return flat
        idx = [cols.index(t) for t in UNIVERSE]
        values = prices.to_numpy(dtype=float, copy=True)
        now = values[n - 1, idx]
        then = values[n - 1 - HORIZON, idx]
        if not (np.all(np.isfinite(now)) and np.all(np.isfinite(then))):
            return flat
        if np.any(now <= 0.0) or np.any(then <= 0.0):
            return flat

        pair_change = np.log(now / then)
        usd_value_change = pair_change * SIGN   # change in currency j's USD value
        signal = -usd_value_change              # value score

        order = np.argsort(signal, kind="stable")
        ranks = np.empty(len(signal))
        ranks[order] = np.arange(1, len(signal) + 1, dtype=float)
        raw = ranks - ranks.mean()
        total = float(np.abs(raw).sum())
        if not np.isfinite(total) or total <= 0.0:
            return flat
        w = raw * (GROSS / total)

        return {t: float(w[i] * SIGN[i]) for i, t in enumerate(UNIVERSE)}

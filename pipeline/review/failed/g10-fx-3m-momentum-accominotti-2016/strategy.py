"""G10 currency 3-month momentum (top 3 vs bottom 3 against USD).

Paper: Accominotti, O. and Chambers, D. (2016), "If You're So Smart: John
Maynard Keynes and Currency Speculation in the Interwar Years", The Journal of
Economic History. doi:10.1017/s0022050716000589

Rules (meta.json "rules"):
1. Universe: nine pairs versus USD: EUR_USD, GBP_USD, AUD_USD, NZD_USD,
   USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK.
2. At each month-end (last session of the month), compute each currency's
   strength versus USD as its return over the past 63 weekdays (about 3
   months). For pairs quoted as BASE_USD (EUR, GBP, AUD, NZD), strength =
   pair price / price 63 sessions ago - 1. For pairs quoted as USD_X (JPY,
   CHF, CAD, NOK, SEK), strength = price 63 sessions ago / price - 1, so a
   rising USD_X pair means a weaker currency.
3. Rank the nine currencies by strength. The 3 strongest are longs and the
   3 weakest are shorts.
4. Long a currency against USD means a positive weight in BASE_USD pairs and
   a negative weight in USD_X pairs. Short a currency means the opposite.
5. Each of the 6 selected positions gets weight magnitude 1/6, so gross
   exposure is 1.0. The 3 middle currencies get weight 0.
6. Hold until the next month-end, then recompute the ranking and rebalance
   fully. The strategy is always invested in 6 positions.

Implementation notes
* The 63-weekday return needs 64 rows; with fewer rows (or a missing / non-
  positive price) the strategy returns None and keeps its positions unchanged.
* Ranking is a stable sort by strength, descending, in universe order, so ties
  are broken by pair order: the first 3 are longs, the last 3 are shorts.
* The engine's forced first decision is not a month-end; the latest close is
  used there like any other decision date.
* Prices are spot reference rates; carry is earned/paid by the engine but is
  not part of the signal, as the rules do not mention it.
* Fully vectorised: only two rows of prices are read.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_SESSIONS = 63
N_SIDE = 3
WEIGHT = 1.0 / 6.0
BASE_USD = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
USD_X = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
PAIRS = BASE_USD + USD_X
# +1: pair rises when the currency strengthens (BASE_USD); -1: USD_X.
SIGNS = np.array([1.0] * len(BASE_USD) + [-1.0] * len(USD_X))


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = LOOKBACK_SESSIONS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < LOOKBACK_SESSIONS + 1:
            return None
        rows = prices.reindex(columns=PAIRS).iloc[[-1 - LOOKBACK_SESSIONS, -1]].to_numpy(dtype=float)
        past, now = rows[0], rows[1]
        if not (np.all(np.isfinite(rows)) and np.all(rows > 0.0)):
            return None

        strength = np.where(SIGNS > 0, now / past - 1.0, past / now - 1.0)
        order = np.argsort(-strength, kind="stable")  # ties keep pair order

        pair_w = np.zeros(len(PAIRS))
        pair_w[order[:N_SIDE]] = WEIGHT    # long currencies
        pair_w[order[-N_SIDE:]] = -WEIGHT  # short currencies
        pair_w = pair_w * SIGNS            # currency view -> pair weight sign
        return {p: float(w) for p, w in zip(PAIRS, pair_w)}

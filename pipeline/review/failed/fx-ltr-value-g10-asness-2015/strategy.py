"""G10 currency value via 2.5-year reversal.

Paper: Asness, C. S., Frazzini, A., Israel, R. and Moskowitz, T. J. (2015),
"Fact, Fiction, and Value Investing", The Journal of Portfolio Management
42(1), 34-52. doi:10.3905/jpm.2015.42.1.034

Rules (meta.json "rules"):
1. Universe: 9 USD pairs listed in instruments. For each, define the
   currency's return against USD: for pairs quoted as X_USD (EUR_USD, GBP_USD,
   AUD_USD, NZD_USD) use the pair's price return; for pairs quoted as USD_X
   (USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK) use the negative of the pair's
   log return, so every series measures the foreign currency's strength versus
   USD.
2. At each month-end decision date, compute each currency's log return over
   the past 630 weekdays (about 30 months), skipping nothing.
3. Rank the 9 currencies by this return. Go long the 3 with the lowest returns
   and short the 3 with the highest returns, each at weight 1/3 of the leg,
   with the long leg totalling +0.5 and the short leg -0.5 in currency terms
   (each position weight 1/6).
4. Translate currency positions into pair weights: a long currency in an X_USD
   pair is a long position in that pair; a long currency in a USD_X pair is a
   short position in that pair; a short currency does the opposite. Net USD
   exposure is zero by construction.
5. Hold until the next month-end, then re-rank and rebalance. Gross exposure is
   1.0. Interest rate differentials are earned or paid by the engine via the
   rollover; the signal ignores them.

Implementation notes
* Rules 1 and 2 together are read as: the signal is the log return over 630
  weekdays, log(P_t / P_{t-630}) for X_USD pairs and its negative for USD_X
  pairs (rule 2 asks for log returns throughout).
* The return uses the decision date's close and the close 630 rows earlier, so
  631 rows are needed; lookback = 640. If any series lacks the history or has a
  non-finite or non-positive price, the strategy holds nothing.
* Ties are broken by instrument order: the earlier instrument is picked first
  in both the long (lowest) and short (highest) selections.
* The engine's forced first decision is not a month-end; the same rule is
  applied there.
* The computation is vectorised with numpy: only two rows of prices are read.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK_DAYS = 630
N_SELECT = 3
POSITION = 1.0 / 6.0
X_USD = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
USD_X = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
UNIVERSE = X_USD + USD_X
# +1 for X_USD pairs (pair return = currency return), -1 for USD_X pairs.
SIGN = np.array([1.0] * len(X_USD) + [-1.0] * len(USD_X))


class Strategy(BaseStrategy):
    universe = UNIVERSE
    rebalance = "M"
    lookback = 640

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LOOKBACK_DAYS + 1:
            return {}
        p1 = prices[UNIVERSE].iloc[-1].to_numpy(dtype=float)
        p0 = prices[UNIVERSE].iloc[-1 - LOOKBACK_DAYS].to_numpy(dtype=float)
        if not (np.all(np.isfinite(p1)) and np.all(np.isfinite(p0))):
            return {}
        if np.any(p1 <= 0.0) or np.any(p0 <= 0.0):
            return {}

        signal = SIGN * np.log(p1 / p0)  # currency strength vs USD
        idx = np.arange(len(UNIVERSE))
        # np.lexsort sorts by the last key first; idx breaks ties by instrument order.
        lowest = np.lexsort((idx, signal))[:N_SELECT]
        highest = np.lexsort((idx, -signal))[:N_SELECT]

        currency_pos = np.zeros(len(UNIVERSE))
        currency_pos[lowest] = POSITION    # long the currency
        currency_pos[highest] = -POSITION  # short the currency
        pair_w = currency_pos * SIGN
        return {t: float(w) for t, w in zip(UNIVERSE, pair_w)}

"""G10 currency value and momentum blend.

Paper: Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), "Value and
Momentum Everywhere", The Journal of Finance 68(3), 929-985.
doi:10.1111/jofi.12021

Rules (meta.json "rules"):
1. Universe: the ten G10 currencies, traded through the nine USD pairs listed.
   Every pair is converted into a value of each currency in USD terms: for pairs
   quoted with USD as base (USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK), the
   currency's USD value is the inverse of the pair price.
2. At each month-end, for each non-USD currency compute momentum as the log
   change of its USD value over the past 12 months (about 252 weekdays),
   skipping nothing.
3. Value proxy: minus the log change of the currency's USD value over the past
   5 years (about 1300 weekdays, using the last 5 years of data available to the
   engine; if less than 1300 weekdays are available, use the longest available
   window of at least 700 weekdays, which is the window limit). Higher value
   means a cheaper currency.
4. For each signal, cross-sectionally rank the nine currencies and convert ranks
   to z-scores (subtract the mean rank and divide by the standard deviation of
   the ranks). Blend score = 0.5 * momentum z-score + 0.5 * value z-score.
5. Go long the top three currencies by blend score and short the bottom three,
   each with weight 1/3 of the long leg's 0.5 of NAV (long total +0.5, short
   total -0.5, so gross exposure is 1.0), expressed as positions in the USD
   pairs: long a currency means long EUR_USD (base) or short USD_JPY (inverted
   pairs), and so on. The remaining three currencies get zero weight.
6. Rebalance monthly and hold until the next month-end.

Implementation notes
* The engine's history window is limited to about 700 sessions (a lookback of
  1300+ weekdays made validation time out), so lookback = 701 weekdays and the
  value window is the window limit of rule 3: 700 weekdays (about 2.7 years),
  log(V_t / V_{t-700}). With fewer than 700 weekdays of history, nothing is held.
* Momentum uses 252 weekdays: log(V_t / V_{t-252}) on the USD value V.
* The nine non-USD currencies are ranked (the USD leg is implicit in the pairs).
  Ties in ranks get the average rank. Rank z-scores use the population standard
  deviation (ddof=0); this scales both signals alike and does not change the
  ordering. Ties in the blend score are broken by ticker name.
* Signals use spot prices only; carry is not part of the rules.
* If any currency has a missing signal, nothing is held for that month.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_WINDOW = 252
VALUE_WINDOW = 1300
MIN_VALUE_WINDOW = 700
N_SIDE = 3
LEG_WEIGHT = 0.5
USD_QUOTE = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
USD_BASE = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]


def _rank_z(signal: pd.Series) -> pd.Series:
    ranks = signal.rank(method="average")
    std = float(ranks.std(ddof=0))
    if std <= 0.0 or not np.isfinite(std):
        return ranks * 0.0
    return (ranks - ranks.mean()) / std


class Strategy(BaseStrategy):
    universe = USD_QUOTE + USD_BASE
    rebalance = "M"
    lookback = MIN_VALUE_WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        value_window = min(VALUE_WINDOW, len(prices) - 1)
        if value_window < MIN_VALUE_WINDOW:
            return {}

        # Log USD value of each currency: log price for X_USD, minus log price for USD_X.
        log_p = np.log(prices[self.universe])
        sign = pd.Series({t: (1.0 if t in USD_QUOTE else -1.0) for t in self.universe})
        log_usd = log_p * sign

        momentum = log_usd.iloc[-1] - log_usd.iloc[-1 - MOM_WINDOW]
        value = -(log_usd.iloc[-1] - log_usd.iloc[-1 - value_window])
        if momentum.isna().any() or value.isna().any():
            return {}

        score = 0.5 * _rank_z(momentum) + 0.5 * _rank_z(value)
        order = sorted(self.universe, key=lambda t: (-float(score[t]), t))
        longs, shorts = order[:N_SIDE], order[-N_SIDE:]

        per_ccy = LEG_WEIGHT / N_SIDE
        out: dict[str, float] = {}
        for t in self.universe:
            ccy_w = per_ccy if t in longs else (-per_ccy if t in shorts else 0.0)
            out[t] = float(ccy_w * sign[t])
        return out

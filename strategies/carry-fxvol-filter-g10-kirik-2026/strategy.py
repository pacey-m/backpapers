"""G10 carry trade with an exchange-rate volatility filter.

Paper (inspiration only): Kirik, S. and Konak, F. (2026), "Determinants of
Carry Trade Investments: An ARDL Model Analysis for Turkiye", Zenodo.
doi:10.5281/zenodo.25517133

Rules (meta.json "rules"):
1. At each month-end, read the annual interest-rate difference of each pair on
   the decision date. Compute each currency's rate relative to USD: for X_USD
   pairs it is the pair's difference, for USD_X pairs it is minus the pair's
   difference.
2. Rank the nine non-USD currencies by this rate. The long candidates are the
   top 3 and the short candidates are the bottom 3.
3. For each candidate, compute the standard deviation of daily log returns of
   its pair over the last 60 sessions. Compute the same measure at each of the
   previous 500 sessions (rolling) and take its 80th percentile. If the current
   value exceeds that percentile, exclude the candidate and hold nothing in it.
4. Each retained candidate gets weight 0.30 of NAV. Long a currency: weight
   +0.30 in X_USD, or -0.30 in USD_X. Short a currency: the reverse. Maximum
   gross exposure is 1.8.
5. Hold until the next month-end rebalance. Excluded slices stay in cash.

Implementation notes
* lookback = 562 weekdays: 561 log returns give the current 60-session
  volatility plus the 500 rolling values at the previous 500 sessions.
* If fewer than 500 previous rolling values exist, all available ones are used,
  with a minimum of 120; with fewer than 120 the strategy holds nothing
  (extraction notes). The percentile uses linear interpolation (pandas default).
* Volatility is computed on the pair's own spot price; it is the same whether
  the currency is quoted as X_USD or USD_X.
* If ctx.carry lacks any of the nine pairs, nothing is held.
* Rank ties are broken alphabetically by currency code (deterministic).
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the data available on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_SELECT = 3
VOL_WINDOW = 60
PCTL_HISTORY = 500
MIN_HISTORY = 120
PERCENTILE = 0.80
SLICE = 0.30


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = VOL_WINDOW + PCTL_HISTORY + 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if any(p not in ctx.carry for p in self.universe):
            return flat

        # currency -> (pair, sign): sign +1 if X_USD, -1 if USD_X
        info: dict[str, tuple[str, float]] = {}
        rates: dict[str, float] = {}
        for pair in self.universe:
            base, quote = pair.split("_")
            if quote == "USD":
                ccy, sign = base, 1.0
            else:
                ccy, sign = quote, -1.0
            rate = float(ctx.carry[pair])
            if not np.isfinite(rate):
                return flat
            info[ccy] = (pair, sign)
            rates[ccy] = sign * rate

        ranked = sorted(rates, key=lambda c: (-rates[c], c))
        longs = ranked[:N_SELECT]
        shorts = ranked[-N_SELECT:]

        log_ret = np.log(prices).diff()
        vol = log_ret.rolling(VOL_WINDOW).std()

        out = dict(flat)
        for ccy, direction in [(c, 1.0) for c in longs] + [(c, -1.0) for c in shorts]:
            pair, sign = info[ccy]
            series = vol[pair]
            current = series.iloc[-1]
            history = series.iloc[:-1].dropna().iloc[-PCTL_HISTORY:]
            if not np.isfinite(current) or len(history) < MIN_HISTORY:
                continue
            threshold = float(history.quantile(PERCENTILE))
            if float(current) > threshold:
                continue
            out[pair] = float(direction * sign * SLICE)
        return out

"""Floating-regime G10 currency carry trade.

Paper: Accominotti, O., Cen, J., Chambers, D. and Marsh, I. W. (2019),
"Currency Regimes and the Carry Trade", Journal of Financial and Quantitative
Analysis 54(5), 2233-2260. doi:10.1017/s002210901900019x

Rules (meta.json "rules"):
1. Universe: the ten G10 currencies (USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD,
   NOK, SEK), held through the nine USD pairs listed in instruments. Rebalance
   on the last weekday session of each month.
2. Currency interest rate: for each non-USD currency i, take its annual rate
   difference against USD from the engine's interest-rate-difference reading
   for the pair (sign-adjusted so it is rate_i minus rate_USD). USD has
   difference 0. Call this fd_i.
3. Cross rates: for every pair of the ten currencies (i,j), build the daily log
   return of currency i in terms of currency j from the USD pairs.
4. Regime classification: for each pair (i,j), compute an exponentially
   weighted volatility from daily absolute log returns:
   sigma = 100 * sqrt(260 * (1-0.99) * sum_{u>=0} 0.99^u * |r_{t-u}|), using up
   to the available history of about 700 days. The pair is floating if
   sigma >= 4 (percent per year), otherwise fixed.
5. Pair weights: for each floating pair (i,j), raw weight w_ij = fd_i - fd_j.
   Fixed pairs get weight 0.
6. Effective currency weight vs USD: e_i = sum_j (fd_i - fd_j) * I_ij over all
   j (USD included, fd_USD = 0). USD's weight is implicit.
7. Scaling: scale all e_i by one factor so that the sum of absolute weights
   across the nine USD pairs equals 1.5. If every pair is fixed or all weights
   are zero, hold cash.
8. Convert to positions: CCY_USD pairs (EUR, GBP, AUD, NZD) get +e_i; USD_CCY
   pairs (JPY, CHF, CAD, NOK, SEK) get -e_i.
9. Hold the weights until the next month-end.

Implementation notes
* Each currency's daily log return in USD is +dlog(CCY_USD) or -dlog(USD_CCY);
  USD's is 0. The cross return of i per j is r_i - r_j, so (i,j) and (j,i)
  share one regime.
* Rule 4 is implemented exactly as written: absolute (not squared) log returns
  inside the square root. With this formula sigma is far above 4 for any pair
  that moves at all, so in practice nearly every pair is classified floating
  and only a genuinely static (pegged, zero-movement) pair is fixed.
* The EWMA sum runs over all daily returns in the window (lookback 700 rows,
  699 returns), u = 0 being the latest. Missing returns count as 0. Per the
  extraction notes, a pair with fewer than 60 returns is treated as floating.
* fd_i = ctx.carry["CCY_USD"] or -ctx.carry["USD_CCY"]. If ctx.carry lacks any
  of the nine pairs, the strategy holds nothing (cash).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

DECAY = 0.99
ANNUAL = 260.0
FLOAT_THRESHOLD = 4.0
MIN_HISTORY = 60
GROSS_TARGET = 1.5

CCY_USD = {"EUR": "EUR_USD", "GBP": "GBP_USD", "AUD": "AUD_USD", "NZD": "NZD_USD"}
USD_CCY = {"JPY": "USD_JPY", "CHF": "USD_CHF", "CAD": "USD_CAD",
           "NOK": "USD_NOK", "SEK": "USD_SEK"}
NON_USD = list(CCY_USD) + list(USD_CCY)
CURRENCIES = ["USD"] + NON_USD


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
                "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if any(p not in ctx.carry for p in self.universe):
            return {}

        # Rate differences vs USD
        fd = {"USD": 0.0}
        for c, p in CCY_USD.items():
            fd[c] = float(ctx.carry[p])
        for c, p in USD_CCY.items():
            fd[c] = -float(ctx.carry[p])

        # Daily log returns of each currency in USD
        logp = np.log(prices)
        rets = logp.diff().iloc[1:]
        ccy_ret = pd.DataFrame(index=rets.index)
        ccy_ret["USD"] = 0.0
        for c, p in CCY_USD.items():
            ccy_ret[c] = rets[p]
        for c, p in USD_CCY.items():
            ccy_ret[c] = -rets[p]

        n = len(ccy_ret)
        decay_w = DECAY ** np.arange(n)[::-1]  # latest return gets 0.99^0

        def is_floating(i: str, j: str) -> bool:
            if n < MIN_HISTORY:
                return True
            cross = (ccy_ret[i] - ccy_ret[j]).abs().to_numpy(dtype=float)
            cross = np.where(np.isfinite(cross), cross, 0.0)
            s = float((decay_w * cross).sum())
            sigma = 100.0 * float(np.sqrt(ANNUAL * (1.0 - DECAY) * s))
            return sigma >= FLOAT_THRESHOLD

        floating = {}
        for a in range(len(CURRENCIES)):
            for b in range(a + 1, len(CURRENCIES)):
                i, j = CURRENCIES[a], CURRENCIES[b]
                f = is_floating(i, j)
                floating[(i, j)] = f
                floating[(j, i)] = f

        # Effective weights vs USD
        e = {}
        for i in NON_USD:
            e[i] = sum(fd[i] - fd[j] for j in CURRENCIES
                       if j != i and floating[(i, j)])

        pos = {CCY_USD[c]: e[c] for c in CCY_USD}
        pos.update({USD_CCY[c]: -e[c] for c in USD_CCY})

        gross = sum(abs(w) for w in pos.values())
        if not np.isfinite(gross) or gross <= 0.0:
            return {}
        scale = GROSS_TARGET / gross
        return {p: float(w * scale) for p, w in pos.items()}

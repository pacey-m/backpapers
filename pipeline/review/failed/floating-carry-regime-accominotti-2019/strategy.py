"""Floating-regime G10 currency carry trade.

Paper: Accominotti, O., Cen, J., Chambers, D. and Marsh, I. W. (2019),
"Currency Regimes and the Carry Trade", Journal of Financial and Quantitative
Analysis 54(5), 2233-2260. doi:10.1017/s002210901900019x

Rules (meta.json "rules"):
1. At each month-end (last NYSE-session-based month-end decision date), work
   with the 10 G10 currencies: USD and the nine non-USD currencies EUR, GBP,
   AUD, NZD, JPY, CHF, CAD, NOK, SEK.
2. For each non-USD currency i, take its interest-rate differential versus USD
   from the engine's pair carry: for pairs quoted CCY_USD (EUR, GBP, AUD, NZD)
   fd_i = pair rate difference (r_CCY - r_USD); for pairs quoted USD_CCY (JPY,
   CHF, CAD, NOK, SEK) fd_i = -(pair rate difference). fd_USD = 0.
3. Regime filter: for each USD pair compute the EWMA annualised volatility of
   daily log returns, sigma = 100*sqrt(260*(1-0.99)*sum_{u>=0} 0.99^u*|r_{t-u}|)
   (using absolute daily returns, over the available history, up to the
   decision date). A currency is floating if its USD-pair sigma is at least 4
   (percent a year); otherwise exclude it. Also compute the same sigma for
   EUR_CHF; if it is below 4, exclude CHF as well (franc pegged to euro). USD
   is always included.
4. Among included currencies (including USD with fd=0), compute the
   cross-sectional mean of fd. Raw weight of currency i = fd_i - mean. Scale
   all raw weights by one factor so that the positive weights sum to 1 and the
   negative weights sum to -1 (gross 2 including the implied USD leg).
5. Trade the USD pairs: for pairs quoted CCY_USD the pair weight equals the
   currency weight; for pairs quoted USD_CCY the pair weight equals minus the
   currency weight. USD's own weight is implicit (the residual) and is not
   traded. Excluded currencies and EUR_CHF get weight 0. If fewer than 3
   currencies are included, hold no position.
6. Hold the weights until the next month-end. Cash earns nothing; positions
   need no cash. Expected to be fully invested almost always.

Implementation notes
* sigma is computed exactly as the formula in rule 3 is written (square root
  of the EWMA of absolute daily log returns times 260, times 100). The EWMA
  weights 0.99^u are normalised by their sum over the available returns, so a
  short history is not biased down (extraction note). If sigma cannot be
  computed (no returns), the currency is treated as floating.
* "Available history" is the lookback window of 500 weekdays (0.99^500 < 1%),
  computed with plain numpy over all pairs at once to keep validation fast.
* The count of "included currencies" for the fewer-than-3 rule includes USD.
* If ctx.carry lacks any of the nine USD pairs, or all differentials are equal
  (no positive raw weight), no position is held.
* The engine's forced first decision is not a month-end; the same rule is
  applied there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

DECAY = 0.99
DAYS_PER_YEAR = 260
VOL_THRESHOLD = 4.0          # percent a year
MIN_INCLUDED = 3             # currencies, USD included

# currency -> (pair, sign): fd = sign * carry[pair]; pair weight = sign * currency weight
USD_PAIRS = {
    "EUR": ("EUR_USD", 1.0),
    "GBP": ("GBP_USD", 1.0),
    "AUD": ("AUD_USD", 1.0),
    "NZD": ("NZD_USD", 1.0),
    "JPY": ("USD_JPY", -1.0),
    "CHF": ("USD_CHF", -1.0),
    "CAD": ("USD_CAD", -1.0),
    "NOK": ("USD_NOK", -1.0),
    "SEK": ("USD_SEK", -1.0),
}
PEG_PAIR = "EUR_CHF"


def ewma_sigmas(prices: pd.DataFrame) -> dict[str, float]:
    """sigma per column = 100*sqrt(260*EWMA(|log return|)), weights normalised; NaN if none."""
    values = prices.to_numpy(dtype=float)
    out: dict[str, float] = {}
    for j, col in enumerate(prices.columns):
        p = values[:, j]
        p = p[np.isfinite(p) & (p > 0.0)]
        if len(p) < 2:
            out[col] = float("nan")
            continue
        r = np.abs(np.diff(np.log(p)))
        n = len(r)
        w = DECAY ** np.arange(n - 1, -1, -1, dtype=float)  # u = 0 for the latest return
        ewma = float(np.dot(w, r) / w.sum())
        out[col] = 100.0 * math.sqrt(DAYS_PER_YEAR * ewma)
    return out


def is_floating(sigma: float) -> bool:
    return (not math.isfinite(sigma)) or sigma >= VOL_THRESHOLD


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
        "EUR_CHF",
    ]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if any(pair not in ctx.carry for pair, _ in USD_PAIRS.values()):
            return flat

        sigma = ewma_sigmas(prices)
        peg_floating = is_floating(sigma.get(PEG_PAIR, float("nan")))

        fd = {"USD": 0.0}
        for ccy, (pair, sign) in USD_PAIRS.items():
            if not is_floating(sigma.get(pair, float("nan"))):
                continue
            if ccy == "CHF" and not peg_floating:
                continue
            carry = float(ctx.carry[pair])
            if not math.isfinite(carry):
                return flat
            fd[ccy] = sign * carry

        if len(fd) < MIN_INCLUDED:
            return flat

        mean = sum(fd.values()) / len(fd)
        raw = {c: v - mean for c, v in fd.items()}
        pos_sum = sum(v for v in raw.values() if v > 0.0)
        if pos_sum <= 0.0:
            return flat
        scale = 1.0 / pos_sum

        out = dict(flat)
        for ccy, (pair, sign) in USD_PAIRS.items():
            if ccy in raw:
                out[pair] = float(sign * raw[ccy] * scale)
        return out

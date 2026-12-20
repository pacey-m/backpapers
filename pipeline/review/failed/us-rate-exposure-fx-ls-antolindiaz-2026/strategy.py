"""Currency exposure to U.S. rate shocks, long-short (proxy).

Paper: Antolin-Diaz, J., Cenedese, G., Han, S. and Sarno, L. (2026),
"U.S. Interest Rate Surprises and Currency Returns", Review of Financial
Studies. doi:10.1093/rfs/hhag109

Rules (meta.json "rules"):
1. Universe: nine foreign currencies (EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK,
   SEK) against USD via the listed pairs. Foreign-currency return = pair return
   for EUR_USD, GBP_USD, AUD_USD and NZD_USD, and minus the pair return for the
   USD_xxx pairs.
2. At each month-end, compute each currency's daily USD return over the last
   260 weekdays. Build an equal-weight basket return of the nine currencies.
3. Dollar beta of each currency = OLS slope of its daily return on the basket
   return over those 260 days.
4. Carry of each currency = interest-rate difference foreign minus USD on the
   decision date, as supplied by the engine.
5. Exposure index = cross-sectional z-score of dollar beta plus
   cross-sectional z-score of carry.
6. Rank the nine currencies on the index. Go long the top 3 with weight +1/3
   each and short the bottom 3 with weight -1/3 each, as foreign-currency
   exposure, so gross exposure is 2.0. Translate to pair weights: the weight on
   a USD_xxx pair is the negative of the currency weight.
7. Hold for a month and rebalance at the next month-end. The strategy is
   always invested.

Implementation notes
* 260 daily returns need 261 closes; lookback = 300 weekdays leaves margin.
  If fewer than 260 complete return rows are available the decision is skipped
  (None = keep the current positions), as the extraction notes say.
* Foreign carry = ctx.carry["X_USD"] for xxx_USD pairs and -ctx.carry["USD_X"]
  for USD_xxx pairs. If any pair's carry is missing, hold nothing (contract
  guidance for forex carry strategies).
* Z-scores use the population standard deviation (ddof=0); a zero dispersion
  gives a z-score of 0.
* Ties in the index are broken by the order of the universe list (stable sort).
* The computation is done in plain numpy arrays for speed.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 260
N_SIDE = 3
LEG_WEIGHT = 1.0 / 3.0
USD_QUOTE = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
USD_BASE = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
PAIRS = USD_QUOTE + USD_BASE
SIGN = np.array([1.0] * len(USD_QUOTE) + [-1.0] * len(USD_BASE))


def _zscore(x: np.ndarray) -> np.ndarray:
    sd = float(np.std(x))
    if not (sd > 0.0 and math.isfinite(sd)):
        return np.zeros_like(x)
    return (x - float(np.mean(x))) / sd


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        px = prices.loc[:, PAIRS].to_numpy(dtype=float, copy=True)
        if px.shape[0] < 2:
            return None
        ret = px[1:] / px[:-1] - 1.0
        ret = ret[np.all(np.isfinite(ret), axis=1)]
        if ret.shape[0] < WINDOW:
            return None
        fx_ret = ret[-WINDOW:] * SIGN
        basket = fx_ret.mean(axis=1)

        dev_b = basket - basket.mean()
        var_b = float(np.dot(dev_b, dev_b))
        if not var_b > 0.0:
            return {}
        beta = (fx_ret - fx_ret.mean(axis=0)).T.dot(dev_b) / var_b

        if any(p not in ctx.carry for p in PAIRS):
            return {}
        carry = np.array([float(ctx.carry[p]) for p in PAIRS]) * SIGN
        if not (np.all(np.isfinite(beta)) and np.all(np.isfinite(carry))):
            return {}

        index = _zscore(beta) + _zscore(carry)
        order = np.argsort(-index, kind="stable")
        longs = set(int(i) for i in order[:N_SIDE])
        shorts = set(int(i) for i in order[-N_SIDE:])

        out: dict[str, float] = {}
        for i, p in enumerate(PAIRS):
            w = LEG_WEIGHT if i in longs else (-LEG_WEIGHT if i in shorts else 0.0)
            out[p] = float(SIGN[i] * w)
        return out

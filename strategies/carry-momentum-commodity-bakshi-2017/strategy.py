"""Commodity carry plus momentum long-short factors.

Paper: Bakshi, G., Gao, X. and Rossi, A. G. P. (2017), "Understanding the
Sources of Risk Underlying the Cross Section of Commodity Returns",
Management Science. doi:10.1287/mnsc.2017.2840

Rules (meta.json "rules"):
1. Universe: the 23 commodity futures listed in instruments (front contract,
   back-adjusted).
2. At each month-end, compute for every market (a) carry = annualised roll
   yield of the front vs next contract on that date (positive =
   backwardation), and (b) momentum = cumulative return of the front-contract
   series over the past 252 sessions.
3. Carry book: rank markets by carry. Go long the top third (about 7 markets)
   and short the bottom third, equal weighted, with +0.5 total on the long leg
   and -0.5 total on the short leg.
4. Momentum book: same construction, ranking by 12-month momentum, long the
   top third and short the bottom third, with +0.5 and -0.5 in total.
5. Final weight of each market = 0.5 x carry-book weight + 0.5 x momentum-book
   weight. A market in both legs of the same side gets the combined weight,
   and opposite signals partly offset. Gross exposure is at most 1.0.
6. Drop markets with missing carry or momentum data on the date. Hold until
   the next month-end rebalance.

Implementation notes
* Carry is ``ctx.carry[ticker]`` (the engine's annualised front vs next roll
  yield). A market missing from ``ctx.carry`` or with a non-finite value is
  dropped.
* Momentum is the product of (1 + daily return) over the last 252 sessions,
  minus 1, from the back-adjusted front series (253 prices). A market without
  253 valid prices is dropped.
* "Drop markets with missing carry or momentum data" is read as: a market must
  have both signals to enter either book, so both books rank the same set of
  n markets.
* With n valid markets, each leg holds k = max(1, round(n / 3)) markets.
  Ties are broken deterministically by ticker name. If the two legs overlap
  (very small n), the long and short weights simply add up.
* The engine's forced first decision is not a month-end; the same rule is
  applied there with that day's data.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_WINDOW = 252
LEG_TOTAL = 0.5
BOOK_MIX = 0.5


def _book(signal: dict[str, float]) -> dict[str, float]:
    """Long the top third, short the bottom third, +0.5 / -0.5 in total."""
    n = len(signal)
    if n == 0:
        return {}
    k = max(1, int(round(n / 3.0)))
    top = sorted(signal, key=lambda t: (-signal[t], t))[:k]
    bottom = sorted(signal, key=lambda t: (signal[t], t))[:k]
    w: dict[str, float] = {}
    for t in top:
        w[t] = w.get(t, 0.0) + LEG_TOTAL / k
    for t in bottom:
        w[t] = w.get(t, 0.0) - LEG_TOTAL / k
    return w


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "KE=F", "ZM=F", "ZL=F",
        "LE=F", "HE=F", "GF=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(MOM_WINDOW + 1):]
        carry: dict[str, float] = {}
        mom: dict[str, float] = {}
        for t in self.universe:
            c = ctx.carry.get(t)
            if c is None or not math.isfinite(float(c)):
                continue
            if t not in window.columns or len(window) < MOM_WINDOW + 1:
                continue
            series = window[t]
            if series.isna().any():
                continue
            rets = series.pct_change().iloc[1:].to_numpy(dtype=float)
            m = float(np.prod(1.0 + rets)) - 1.0
            if not math.isfinite(m):
                continue
            carry[t] = float(c)
            mom[t] = m

        carry_w = _book(carry)
        mom_w = _book(mom)
        out: dict[str, float] = {}
        for t in self.universe:
            w = BOOK_MIX * carry_w.get(t, 0.0) + BOOK_MIX * mom_w.get(t, 0.0)
            out[t] = float(w)
        return out

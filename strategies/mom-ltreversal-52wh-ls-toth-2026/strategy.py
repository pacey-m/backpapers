"""Momentum plus long-term reversal with a 52-week-high filter (long-short, S&P 500).

Paper: Toth, P. and Zausinova, J. (2026), "Choosing an investment strategy for
retirement portfolios under regulatory constraints: evidence from the Eurozone",
Journal of Entrepreneurship and Sustainability Issues. doi:10.9770/j8353583372
(Implemented from the abstract only; see meta.replication.deviations.)

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time). Decide on the
   last session of each month. Exclude stocks with fewer than 480 sessions of history.
2. Momentum signal MOM = close[t-21] / close[t-252] - 1, the 12-month return
   skipping the latest month.
3. Long-term reversal signal REV = -(close[t-252] / close[t-480] - 1). This is a
   roughly 24-month window ending 12 months ago, a proxy for the paper's 5-year
   reversal. The more negative the past return, the higher REV.
4. Composite score = average of the cross-sectional percentile ranks of MOM and
   REV (0 to 1 each).
5. 52-week-high filter: compute prox = close[t] / max(close over the last 252
   sessions). Only stocks with prox >= 0.90 are eligible for the long leg.
6. Long leg: among eligible stocks, take the top 20% by composite score (at least
   10 stocks, otherwise hold no longs). Short leg: the bottom 20% by composite
   score among all stocks, with no filter.
7. Volatility: standard deviation of daily returns over the last 60 sessions.
   Within each leg, weight is proportional to 1/vol, normalised so the long leg
   sums to +1.0 and the short leg to -1.0 (gross exposure 2.0).
8. If a leg is empty, hold nothing in that leg. Rebalance to the new targets each
   month-end; the remainder is cash.

Implementation notes
* Positions by row: t = iloc[-1], t-21 = iloc[-22], t-252 = iloc[-253],
  t-480 = iloc[-481], so lookback = 481. Only stocks priced (non-NaN) on every
  row of the 481-session window are used ("at least 480 sessions of history").
* The 252-session max for the 52-week high includes the close at t.
* Volatility uses the 60 daily returns from the last 61 closes (sample std).
  Stocks with a zero or non-finite volatility cannot get an inverse-vol weight
  and are dropped from the universe before ranking (assumption).
* "Top/bottom 20%" = floor(0.2 * count) stocks. Percentile ranks use
  rank(pct=True) over all usable stocks; ties in the score are broken by ticker.
* In the rare case a stock falls in both legs its two weights are added.
* A final rescale only guards against floating-point rounding pushing gross
  exposure a hair above 2.0; it does not change the intended weights.
* The engine's forced first decision is not a month-end; the rules are applied
  to the latest close as usual.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 480
SKIP = 21
MOM_LAG = 252
HIGH_WINDOW = 252
PROX_MIN = 0.90
QUANTILE = 0.20
MIN_LONGS = 10
VOL_WINDOW = 60
MAX_GROSS = 2.0


def _pick(score: pd.Series, n: int, top: bool) -> list[str]:
    """Top (or bottom) n tickers by score, ties broken by ticker."""
    if n <= 0 or score.empty:
        return []
    ordered = score.sort_index().sort_values(ascending=not top, kind="stable")
    return list(ordered.index[:n])


def _inv_vol(names: list[str], vol: pd.Series, total: float) -> dict[str, float]:
    if not names:
        return {}
    inv = 1.0 / vol[names]
    inv = inv / float(inv.sum())
    return {t: total * float(inv[t]) for t in names}


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = HISTORY + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < HISTORY + 1:
            return {}
        window = prices.iloc[-(HISTORY + 1):]
        p = window.loc[:, window.notna().all()]
        if p.shape[1] == 0:
            return {}

        close_t = p.iloc[-1]
        mom = p.iloc[-(SKIP + 1)] / p.iloc[-(MOM_LAG + 1)] - 1.0
        rev = -(p.iloc[-(MOM_LAG + 1)] / p.iloc[-(HISTORY + 1)] - 1.0)
        prox = close_t / p.iloc[-HIGH_WINDOW:].max()
        vol = p.iloc[-(VOL_WINDOW + 1):].pct_change().iloc[1:].std()

        ok = (
            np.isfinite(mom) & np.isfinite(rev) & np.isfinite(prox)
            & np.isfinite(vol) & (vol > 0.0)
        )
        names = ok[ok].index
        if len(names) == 0:
            return {}
        mom, rev, prox, vol = mom[names], rev[names], prox[names], vol[names]

        score = (mom.rank(pct=True) + rev.rank(pct=True)) / 2.0

        eligible = score[prox >= PROX_MIN]
        n_long = int(math.floor(QUANTILE * len(eligible)))
        longs = _pick(eligible, n_long, top=True) if n_long >= MIN_LONGS else []

        n_short = int(math.floor(QUANTILE * len(score)))
        shorts = _pick(score, n_short, top=False)

        out: dict[str, float] = {}
        for t, w in _inv_vol(longs, vol, 1.0).items():
            out[t] = out.get(t, 0.0) + w
        for t, w in _inv_vol(shorts, vol, -1.0).items():
            out[t] = out.get(t, 0.0) + w

        gross = sum(abs(w) for w in out.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross * (1.0 - 1e-12)
            out = {t: w * scale for t, w in out.items()}
        return {t: float(w) for t, w in out.items() if w != 0.0}

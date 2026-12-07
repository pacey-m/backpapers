"""Trended Momentum: momentum among stocks with clear price trends.

Paper: Cai, C. X., Peng, L. and Keasey, K. (2026), "Trended Momentum",
Journal of Financial and Quantitative Analysis. doi:10.1017/s0022109026103275

Rules (meta.json "rules"):
1. Decisions are taken on the last session of each month (formation date t).
   Universe: the S&P 500 members on that date that have a price on every one of
   the last 253 sessions up to t, with at least 200 non-missing prices in the
   formation window described next.
2. Formation window: the 11 months ending one month before t. Use month-end
   closes. Let P_a be the close on the last session of the month 12 months
   before t, and P_b the close on the last session of the month 1 month before
   t. Month t itself (the most recent month) is skipped.
3. PRET = P_b / P_a - 1 (cumulative 11-month return, skipping the latest month).
4. Trend clarity TC = R^2 of an OLS regression of the daily adjusted close on a
   time index 0,1,2,... over all sessions strictly after the P_a date up to and
   including the P_b date. Require at least 200 valid daily prices, otherwise
   exclude the stock.
5. Sequential double sort: rank eligible stocks into PRET quintiles. Within
   each PRET quintile, rank stocks into TC quintiles.
6. Cohort formed at t: long, equal-weighted, the stocks in the top PRET
   quintile AND top TC quintile within it (clear-trend winners), weights summing
   to +1. Short, equal-weighted, the stocks in the bottom PRET quintile AND top
   TC quintile within it (clear-trend losers), weights summing to -1.
7. Holding: each cohort is held for 6 months (Jegadeesh-Titman overlapping
   portfolios). At each month-end the target portfolio is the average of the
   weights of the 6 most recent cohorts (formed at t, t-1, ..., t-5), each
   scaled by 1/6. Weights are reset to these targets each month-end.
8. Older cohorts are re-formed at each decision from the price window, using
   only data up to their own formation month-end and only the stocks currently
   available in the data. If fewer than 6 cohorts can be formed, average over
   those available, each still scaled by 1/6, and leave the remainder in cash.
9. No market hedge; unused capital is cash earning nothing.

Implementation notes
* Month-ends are the last session of each calendar month in the window; the
  decision date is the latest "month-end" (on the engine's forced first
  decision, which is not a month-end, the decision date stands in for it).
  Cohort k (k = 0..5) is formed at the (k+1)-th latest month-end; its P_b is the
  month-end one month earlier and its P_a the month-end twelve months earlier.
* "Price on every one of the last 253 sessions up to t" is checked on the 253
  rows ending at the cohort's formation date; a cohort whose formation date or
  P_a month-end lies outside the window is skipped (counts as cash).
* Eligibility also requires P_a and P_b to be valid (P_a > 0) and a defined R^2
  (a constant price has none). R^2 is the squared correlation of price and
  time index over the valid prices of the window.
* Quintiles: rank(method="first") on tickers sorted alphabetically (ties broken
  by ticker), bucket = floor((rank - 1) * 5 / n). An empty cell gives a zero leg.
* lookback = 400 sessions covers the oldest cohort's P_a month-end (17 months
  before t) and its 253-session eligibility window.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_COHORTS = 6
N_QUANTILES = 5
FULL_HISTORY = 253
MIN_VALID = 200
SKIP_MONTHS = 1
FORMATION_MONTHS = 12


def _quintile(values: pd.Series) -> pd.Series:
    s = values.sort_index()
    ranks = s.rank(method="first")
    return np.floor((ranks - 1.0) * N_QUANTILES / len(s)).astype(int)


def _trend_r2(window: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    y = window.to_numpy(dtype=float)
    x = np.broadcast_to(np.arange(len(window), dtype=float)[:, None], y.shape)
    mask = ~np.isnan(y)
    count = mask.sum(axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        x_mean = np.where(mask, x, 0.0).sum(axis=0) / count
        y_mean = np.where(mask, y, 0.0).sum(axis=0) / count
        xc = np.where(mask, x - x_mean, 0.0)
        yc = np.where(mask, y - y_mean, 0.0)
        cov = (xc * yc).sum(axis=0)
        vx = (xc * xc).sum(axis=0)
        vy = (yc * yc).sum(axis=0)
        r2 = np.where((vx > 0) & (vy > 0), cov * cov / (vx * vy), np.nan)
    return (pd.Series(r2, index=window.columns),
            pd.Series(count, index=window.columns))


def _cohort(prices: pd.DataFrame, me_pos: np.ndarray, k: int) -> dict[str, float]:
    if len(me_pos) < FORMATION_MONTHS + 1 + k:
        return {}
    f = int(me_pos[-1 - k])
    b = int(me_pos[-1 - k - SKIP_MONTHS])
    a = int(me_pos[-1 - k - FORMATION_MONTHS])
    if f < FULL_HISTORY - 1:
        return {}
    full = prices.iloc[f - FULL_HISTORY + 1:f + 1].notna().all()
    pa = prices.iloc[a]
    pb = prices.iloc[b]
    with np.errstate(invalid="ignore", divide="ignore"):
        pret = pb / pa - 1.0
    tc, count = _trend_r2(prices.iloc[a + 1:b + 1])
    ok = (full & pa.notna() & pb.notna() & (pa > 0) & (count >= MIN_VALID)
          & tc.notna() & np.isfinite(pret))
    pret = pret[ok]
    tc = tc[ok]
    if len(pret) == 0:
        return {}
    pq = _quintile(pret)
    out: dict[str, float] = {}
    for bucket, sign in ((N_QUANTILES - 1, 1.0), (0, -1.0)):
        members = pq.index[pq == bucket]
        if len(members) == 0:
            continue
        tq = _quintile(tc[members])
        picks = tq.index[tq == N_QUANTILES - 1]
        for ticker in picks:
            out[ticker] = out.get(ticker, 0.0) + sign / len(picks)
    return out


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        positions = pd.Series(np.arange(len(prices)), index=prices.index)
        me_pos = positions.groupby(prices.index.to_period("M")).last().to_numpy()
        total = {str(t): 0.0 for t in prices.columns}
        for k in range(N_COHORTS):
            for ticker, w in _cohort(prices, me_pos, k).items():
                total[ticker] += w / N_COHORTS
        return {t: float(w) for t, w in total.items()}

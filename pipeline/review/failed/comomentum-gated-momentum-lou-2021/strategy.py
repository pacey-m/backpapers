"""Comomentum-gated long-short momentum in S&P 500 stocks.

Paper: Lou, D. and Polk, C. (2021), "Comomentum: Inferring Arbitrage Activity
from Return Correlations", Review of Financial Studies 35(7), 3272-3302.
doi:10.1093/rfs/hhab117

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Decide on the last session
   of each month.
2. Define a function COM(d) for a date d using the 252 sessions of closes up to
   d. Momentum score of each stock = return from session d-252 to d-21 (12-1
   months). Rank stocks with full data into deciles; the top decile is winners
   W and the bottom decile is losers L.
3. Compute weekly returns by taking closes every 5 sessions over the 252
   sessions ending at d (about 50 weekly returns). Abnormal return of a stock =
   its weekly return minus the equal-weight average weekly return of all stocks
   in the universe that week.
4. For each stock i in decile W, compute the correlation of its abnormal weekly
   returns with the equal-weight average abnormal weekly return of the other
   stocks in W (excluding i). COMOM_W = average over i. Do the same for L to
   get COMOM_L. COM(d) = 0.5*(COMOM_W + COMOM_L).
5. Compute COM at the current month-end and at each earlier month-end (every 21
   sessions back) for which the available history (about 700 sessions) allows
   a full 252-session window, at least 12 past values.
6. If the current COM is at or below the median of the past COM values
   (excluding the current one), hold the momentum portfolio: equal-weight long
   the winner decile with total weight +0.5 and equal-weight short the loser
   decile with total weight -0.5.
7. Otherwise (high comomentum) hold no positions (all cash). Positions are
   rebalanced at each month-end.

Implementation notes
* The window for COM(d) is the rows d-252 .. d (253 closes), so the 12-1
  momentum return p[d-21]/p[d-252] - 1 and the weekly closes both fit in it.
  Earlier "month-ends" are the rows 21, 42, ... sessions before the decision
  date, using only data up to that row.
* Stocks are today's index columns; for each window only those with a full,
  positive price history over the window are used (others are dropped).
  The universe average for abnormal returns is over those same stocks.
* Decile size = floor(n/10); a window with fewer than 5 stocks per decile gives
  no COM value. Ties in the momentum ranking are broken by ticker.
* Weekly closes are every 5th row counting back from d (51 closes, 50 returns).
* Stocks with zero abnormal-return variance (or a zero-variance "others"
  average) are skipped when averaging the correlations.
* If the current COM is undefined or fewer than 12 past COM values exist, the
  strategy holds nothing (cash).
* lookback = 700 sessions gives up to 21 past COM values.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252          # sessions back from d to the start of the window
SKIP = 21             # momentum skips the last 21 sessions
STEP = 21             # sessions between month-ends
WEEK = 5              # sessions per "week"
MIN_PAST = 12         # minimum number of past COM values
MIN_DECILE = 5        # minimum stocks per decile
LEG = 0.5             # gross weight per leg


def _comom(abn: np.ndarray) -> float:
    """Average correlation of each column with the mean of the other columns."""
    m = abn.shape[1]
    if m < 2:
        return float("nan")
    total = abn.sum(axis=1, keepdims=True)
    others = (total - abn) / (m - 1)
    a = abn - abn.mean(axis=0)
    o = others - others.mean(axis=0)
    num = (a * o).sum(axis=0)
    den = np.sqrt((a * a).sum(axis=0) * (o * o).sum(axis=0))
    valid = den > 0
    if not valid.any():
        return float("nan")
    return float(np.mean(num[valid] / den[valid]))


def _com(px: np.ndarray, end: int) -> tuple[float, np.ndarray, np.ndarray]:
    """COM at row ``end`` plus the column indices of winners and losers."""
    empty = np.array([], dtype=int)
    window = px[end - WINDOW:end + 1]
    full = (~np.isnan(window).any(axis=0)) & (np.nan_to_num(window, nan=0.0) > 0).all(axis=0)
    cols = np.flatnonzero(full)
    size = len(cols) // 10
    if size < MIN_DECILE:
        return float("nan"), empty, empty
    w = window[:, cols]
    score = w[-1 - SKIP] / w[0] - 1.0
    order = np.argsort(-score, kind="stable")  # columns are in ticker order
    winners = order[:size]
    losers = order[-size:]

    weekly = w[::-1][::WEEK][::-1]
    rets = weekly[1:] / weekly[:-1] - 1.0
    abn = rets - rets.mean(axis=1, keepdims=True)

    com = 0.5 * (_comom(abn[:, winners]) + _comom(abn[:, losers]))
    return com, cols[winners], cols[losers]


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        ordered = prices.reindex(columns=sorted(prices.columns))
        tickers = list(ordered.columns)
        px = ordered.to_numpy(dtype=float)
        n = px.shape[0]
        last = n - 1
        if last - WINDOW < 0:
            return {}

        current, winners, losers = _com(px, last)
        if not np.isfinite(current):
            return {}

        past = []
        end = last - STEP
        while end - WINDOW >= 0:
            value, _, _ = _com(px, end)
            if np.isfinite(value):
                past.append(value)
            end -= STEP
        if len(past) < MIN_PAST:
            return {}

        if current > float(np.median(past)):
            return {}

        out: dict[str, float] = {}
        for j in winners:
            out[tickers[int(j)]] = LEG / len(winners)
        for j in losers:
            out[tickers[int(j)]] = -LEG / len(losers)
        return out

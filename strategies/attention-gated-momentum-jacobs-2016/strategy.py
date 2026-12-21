"""Momentum gated by a firm-specific inattention proxy.

Paper: Jacobs, H. and Weber, M. (2016), "Losing sight of the trees for the
forest? Attention allocation and anomalies", Quantitative Finance.
doi:10.1080/14697688.2016.1169311

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (month-end). Use adjusted
   daily closes and daily simple returns.
2. Inattention proxy at date t: over the last 60 sessions, build the
   equal-weighted average return of all members that have full data. For each
   member, compute the R-squared of a regression of its daily returns on that
   average return. The proxy is the cross-sectional mean of these R-squared
   values.
3. Reference level: compute the same proxy at every 10th session over the
   previous 250 sessions (windows ending at those dates, using the members
   present at t with full data). The reference is the median of these values.
4. Regime: if the current proxy is at or below the reference median (low
   inattention), momentum is on. Otherwise hold no positions (all cash).
5. Momentum signal when on: for each member with 252 sessions of history,
   compute the return from 252 sessions ago to 21 sessions ago (12-1 month).
6. Rank the signal and go long the top decile, equally weighted, with total
   long weight 0.5. Go short the bottom decile, equally weighted, with total
   short weight -0.5 (gross exposure 1.0, dollar neutral).
7. Rebalance monthly at the last session of each month; recompute everything
   each month. Trades execute at the next close.

Implementation notes
* R-squared of a univariate regression is the squared correlation between the
  stock's returns and the equal-weighted average return.
* A 60-session return window uses 61 closes. "Full data" means no missing (and
  no non-positive) close anywhere in that window. Members are always the
  columns present at t (today's members); for each window, only those with full
  data in that window enter the average and the R-squared mean. Stocks with
  zero return variance in a window are left out of the R-squared mean.
* Reference windows end 10, 20, ..., 250 sessions before t (25 values). The
  oldest needs 250 + 61 = 311 rows, so the strategy holds cash until 311 rows
  are available; lookback = 320.
* Momentum = close 21 sessions ago / close 252 sessions ago - 1, only for
  members with complete data over the last 253 closes.
* If fewer than 100 members qualify for any proxy window or for the momentum
  ranking, that proxy value is dropped (the current proxy missing or no valid
  reference values means cash), and the momentum step holds cash.
* Deciles hold floor(N/10) stocks per side (at least 1). Ties are broken
  deterministically by ticker (stable sort on ticker-sorted signals).
* The engine's forced first decision is not a month-end; the same rules apply.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PROXY_WINDOW = 60          # daily returns per proxy window
REF_STEP = 10              # reference proxies every 10th session
REF_SPAN = 250             # over the previous 250 sessions
MOM_LONG = 252             # momentum start: 252 sessions ago
MOM_SKIP = 21              # momentum end: 21 sessions ago
MIN_MEMBERS = 100
LONG_TOTAL = 0.5
SHORT_TOTAL = -0.5
MIN_ROWS = REF_SPAN + PROXY_WINDOW + 1   # 311


def _complete(window: pd.DataFrame) -> pd.DataFrame:
    """Columns with no missing and no non-positive close in the window."""
    ok = window.notna().all() & (window > 0).all()
    return window.loc[:, ok]


def _proxy(window: pd.DataFrame) -> float:
    """Mean R-squared of members' daily returns on their equal-weighted average."""
    full = _complete(window)
    if full.shape[1] < MIN_MEMBERS:
        return math.nan
    p = full.to_numpy(dtype=float)
    r = p[1:] / p[:-1] - 1.0
    m = r.mean(axis=1)
    rc = r - r.mean(axis=0)
    mc = m - m.mean()
    var_m = float((mc ** 2).sum())
    if var_m <= 0.0:
        return math.nan
    cov = mc @ rc
    var_r = (rc ** 2).sum(axis=0)
    valid = var_r > 0.0
    if not valid.any():
        return math.nan
    r2 = cov[valid] ** 2 / (var_r[valid] * var_m)
    return float(np.mean(r2))


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 320

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        n = len(prices)
        if n < MIN_ROWS:
            return {}

        # Rules 2-4: inattention regime gate.
        current = _proxy(prices.iloc[n - PROXY_WINDOW - 1:])
        if math.isnan(current):
            return {}
        refs = []
        for k in range(REF_STEP, REF_SPAN + 1, REF_STEP):
            end = n - k
            value = _proxy(prices.iloc[end - PROXY_WINDOW - 1:end])
            if not math.isnan(value):
                refs.append(value)
        if not refs:
            return {}
        if current > float(np.median(refs)):
            return {}

        # Rule 5: 12-1 momentum for members with complete 253-close history.
        hist = _complete(prices.iloc[n - MOM_LONG - 1:])
        if hist.shape[1] < MIN_MEMBERS:
            return {}
        signal = (hist.iloc[-MOM_SKIP - 1] / hist.iloc[0] - 1.0).astype(float)
        signal = signal[np.isfinite(signal)]
        if len(signal) < MIN_MEMBERS:
            return {}

        # Rule 6: top / bottom decile, equal weight, 0.5 / -0.5.
        ranked = signal.sort_index().sort_values(kind="mergesort")
        k = max(len(ranked) // 10, 1)
        shorts = list(ranked.index[:k])
        longs = list(ranked.index[-k:])
        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = LONG_TOTAL / k
        for t in shorts:
            out[str(t)] = SHORT_TOTAL / k
        return out

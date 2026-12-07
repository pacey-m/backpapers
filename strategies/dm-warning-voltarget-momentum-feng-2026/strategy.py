"""Volatility-targeted momentum with Daniel-Moskowitz crash warnings.

Paper: Feng, X., Huang, L. and Li, Z. (2026), "Momentum Timing and Leverage:
Crash Signals, Exposure Caps, and Portfolio Performance", SSRN Working Paper.
doi:10.2139/ssrn.7681385

Rules (meta.json "rules"):
1. Rebalance on the last session of each month. Universe: S&P 500 members on
   that date that have a valid close on both the session 252 sessions earlier
   and the session 21 sessions earlier.
2. Momentum score for each stock: close 21 sessions ago divided by close 252
   sessions ago, minus 1 (12-month return skipping the most recent month).
3. Rank the stocks by score. Winners are the top decile (top 10%, rounded down,
   at least 1 stock); losers are the bottom decile. The base WML portfolio is
   +1/N_w on each winner and -1/N_l on each loser, so each leg has unit weight
   and gross exposure is 2.
4. Realised volatility from prior-month data: rebuild the base WML portfolio as
   of the session 21 sessions before today, using the same 12-1 rule with data
   available up to that session and the members of the current date's universe
   that had data then. Compute its equal-weighted daily returns (long-leg mean
   return minus short-leg mean return) over the last 21 sessions. Annualise the
   standard deviation by multiplying by sqrt(252).
5. Volatility scale = 0.15 / realised volatility, capped at 1.0, so the total
   gross exposure is never above 2.
6. Crash warning (Daniel-Moskowitz style): the bear indicator is on when SPY's
   cumulative return over the past 504 sessions (24 months) is negative. The
   warning is active when the bear indicator is on AND SPY's annualised
   daily-return volatility over the past 126 sessions is above 20%.
7. If the warning is active, multiply the volatility scale by 0.5.
8. Final weights = base WML weights x final scale. SPY weight is always 0.
   Unused capital stays in cash earning nothing. Hold until the next month-end.

Implementation notes
* Row -1 of ``prices`` is today (t); "N sessions ago" is row -(N+1). The past
  portfolio (as of t-21, row -22) uses closes at rows -43 and -274; its daily
  returns are those of sessions t-20..t (21 returns), NaNs skipped within each
  leg's mean. "Current date's universe" = today's member columns.
* If the realised volatility is zero, NaN or cannot be computed (too little
  history, fewer than 2 eligible stocks then), the volatility scale is 1.0.
* Data limit: the S&P 500 member prices start 2016-01-04, so the engine allows
  a lookback of at most 502 sessions. A 504-session SPY return would need 505
  closes, which would leave the bear indicator permanently off. The bear
  indicator therefore uses the longest return the window allows: 501 sessions
  (the full 502-row window, about 23.9 months) instead of 504. This is the one
  deviation from rule 6; with fewer than 502 rows the bear indicator is off.
  The 126-session volatility uses the sample standard deviation of the last
  126 daily returns.
* Deciles: n = max(1, floor(0.1 * N)); fewer than 2 eligible stocks -> no
  position. Ties are broken by ticker order (stable sort over sorted tickers).
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest close as "today".
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
SKIP = 21
FORMATION = 252
DECILE = 0.10
VOL_WINDOW = 21
TARGET_VOL = 0.15
MAX_SCALE = 1.0
BEAR_WINDOW = 501          # rule says 504; limited by the 502-row maximum lookback
MKT_VOL_WINDOW = 126
MKT_VOL_THRESHOLD = 0.20
WARNING_CUT = 0.5


def _legs(start: pd.Series, end: pd.Series) -> tuple[list[str], list[str]]:
    """Winners and losers from 12-1 momentum = end / start - 1 (ties by ticker)."""
    valid = start.notna() & end.notna() & (start > 0) & (end > 0)
    score = (end[valid] / start[valid] - 1.0).sort_index()
    score = score[np.isfinite(score.to_numpy(dtype=float))]
    n_total = len(score)
    if n_total < 2:
        return [], []
    n = max(1, int(math.floor(DECILE * n_total)))
    winners = list(score.sort_values(ascending=False, kind="mergesort").index[:n])
    losers = list(score.sort_values(ascending=True, kind="mergesort").index[:n])
    return winners, losers


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 502

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        stocks = prices[[c for c in prices.columns if c != MARKET]]
        if len(stocks) < FORMATION + 1:
            return {}

        # Current base WML portfolio.
        winners, losers = _legs(stocks.iloc[-(FORMATION + 1)], stocks.iloc[-(SKIP + 1)])
        if not winners or not losers:
            return {}

        # Realised volatility of the WML portfolio formed at t-21.
        scale = 1.0
        past_end = -(SKIP + 1) - SKIP           # row -43
        past_start = -(SKIP + 1) - FORMATION    # row -274
        if len(stocks) >= -past_start:
            pw, pl = _legs(stocks.iloc[past_start], stocks.iloc[past_end])
            if pw and pl:
                window = stocks.iloc[-(VOL_WINDOW + 1):]
                rets = window.pct_change(fill_method=None).iloc[1:]
                wml = rets[pw].mean(axis=1, skipna=True) - rets[pl].mean(axis=1, skipna=True)
                vol = float(wml.std()) * math.sqrt(252.0)
                if math.isfinite(vol) and vol > 0.0:
                    scale = min(TARGET_VOL / vol, MAX_SCALE)

        # Daniel-Moskowitz style crash warning on SPY.
        spy = prices[MARKET]
        bear = False
        if len(spy) >= BEAR_WINDOW + 1:
            past = float(spy.iloc[-(BEAR_WINDOW + 1)])
            bear = past > 0 and float(spy.iloc[-1]) / past - 1.0 < 0.0
        mkt_rets = spy.pct_change(fill_method=None).iloc[-MKT_VOL_WINDOW:]
        mkt_vol = float(mkt_rets.std()) * math.sqrt(252.0)
        high_vol = math.isfinite(mkt_vol) and mkt_vol > MKT_VOL_THRESHOLD
        if bear and high_vol:
            scale *= WARNING_CUT

        out: dict[str, float] = {}
        for t in winners:
            out[t] = float(scale / len(winners))
        for t in losers:
            out[t] = out.get(t, 0.0) - float(scale / len(losers))
        return out

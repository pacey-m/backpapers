"""Market-state-gated long-short momentum.

Paper: Hanauer, M. X. (2014), "Is Japan Different? Evidence on Momentum and
Market Dynamics", International Review of Finance. doi:10.1111/irfi.12024

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Rebalance on the last
   session of each month.
2. Market state: for SPY, state_now = sign of the SPY return over the last 252
   sessions (up if positive, down otherwise). state_prev = sign of the SPY
   return over the 252 sessions ending 63 sessions earlier.
3. Stable regime: state_now equals state_prev. Otherwise the regime is unstable.
4. Stock signal: for each member with full history, the return from 252
   sessions ago to 21 sessions ago (12-1 momentum).
5. In a stable regime: go long the top 20% of stocks by signal, equal weight,
   with a total of +0.5 of NAV. Go short the bottom 20%, equal weight, with a
   total of -0.5 of NAV. Gross exposure is 1.0.
6. In an unstable regime: hold no positions, all cash (weights 0).
7. SPY is signal only and always has weight 0.

Implementation notes
* With t the last row: SPY return over the last 252 sessions is
  p[t] / p[t-252] - 1; the earlier one is p[t-63] / p[t-315] - 1, so 316 rows
  are needed. If SPY lacks that history, stay flat (extraction notes).
* "Full history" = no missing price in the last 253 rows (the 252-session
  window); stock signal is p[t-21] / p[t-252] - 1.
* Fewer than 50 valid stocks -> flat (extraction notes).
* Each leg holds floor(20% of valid stocks) names (at least 1). Ties in the
  signal are broken by ticker (stable sort on alphabetically ordered tickers).
* The forced initial decision is not a month-end; the same rules are applied
  to the latest close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
STATE_WINDOW = 252
STATE_SHIFT = 63
MOM_START = 252
MOM_SKIP = 21
QUANTILE = 0.20
LEG_WEIGHT = 0.5
MIN_STOCKS = 50


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 320

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {MARKET: 0.0}
        need = STATE_WINDOW + STATE_SHIFT + 1
        spy = prices[MARKET].dropna() if MARKET in prices.columns else pd.Series(dtype=float)
        if len(spy) < need or len(prices) < need:
            return flat
        spy = prices[MARKET].iloc[-need:]
        if spy.isna().any() or (spy <= 0).any():
            return flat

        ret_now = spy.iloc[-1] / spy.iloc[-1 - STATE_WINDOW] - 1.0
        ret_prev = spy.iloc[-1 - STATE_SHIFT] / spy.iloc[-1 - STATE_SHIFT - STATE_WINDOW] - 1.0
        if (ret_now > 0.0) != (ret_prev > 0.0):
            return flat  # unstable regime

        stocks = prices.drop(columns=[MARKET]).iloc[-(MOM_START + 1):]
        valid = stocks.columns[stocks.notna().all() & (stocks > 0).all()]
        if len(valid) < MIN_STOCKS:
            return flat
        window = stocks[valid]
        signal = (window.iloc[-1 - MOM_SKIP] / window.iloc[0] - 1.0).sort_index()
        signal = signal[signal.map(math.isfinite)]
        if len(signal) < MIN_STOCKS:
            return flat

        n = max(1, int(math.floor(len(signal) * QUANTILE)))
        longs = signal.sort_values(ascending=False, kind="mergesort").index[:n]
        shorts = signal.sort_values(ascending=True, kind="mergesort").index[:n]

        out: dict[str, float] = {MARKET: 0.0}
        for t in longs:
            out[str(t)] = LEG_WEIGHT / n
        for t in shorts:
            out[str(t)] = -LEG_WEIGHT / n
        return out

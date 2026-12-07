"""Volatility-regime switch between momentum and short-term reversal.

Paper: Agarwal, Y. (2026), "Momentum vs Mean-Reversion Across Volatility
Regimes: Evidence from Nifty 50 Stocks, 2010-2025", SSRN working paper.
doi:10.2139/ssrn.7704338

Rules (meta.json "rules"):
1. Universe: on each weekly decision date (last session of the week), the
   S&P 500 members on that date that have a valid close today and 253 sessions
   ago, and no missing closes over the last 6 sessions.
2. Volatility state: compute SPY daily close-to-close returns and the
   21-session realised volatility (standard deviation of the last 21 daily
   returns) on each session. The state is 'high' if today's 21-session
   volatility is above the median of that series over the last 252 sessions,
   today included. Otherwise it is 'low'. Only data up to the decision date is
   used.
3. Low-volatility state (momentum): for each stock, compute the return from the
   close 252 sessions ago to the close 21 sessions ago (12-1 month momentum).
   Rank the stocks, go long the top decile and short the bottom decile.
4. High-volatility state (reversal): for each stock, compute the return over
   the last 5 sessions (close 5 sessions ago to today's close). Go long the
   bottom decile (biggest losers) and short the top decile (biggest winners).
5. Weights: the long leg is equally weighted to a total of +50% of NAV and the
   short leg is equally weighted to a total of -50% of NAV, for a gross
   exposure of 100%. SPY always has weight 0. The remaining cash earns nothing.
6. The whole book is rebuilt every week. Stocks that leave the index are
   dropped at the next rebalance.

Implementation notes
* "N sessions ago" is row -(N+1) of ``prices`` (today is row -1).
* The volatility series needs 252 values of a 21-return rolling std, i.e. 273
  SPY closes; the stock filter needs 254 rows. Until that history is available
  (or SPY's volatility series has gaps) the strategy holds nothing.
* Rolling std uses ddof=1. Stocks with a NaN or non-finite signal are dropped
  before ranking. Decile size is max(1, floor(N/10)) per side. Ties are broken
  by ticker order (stable sort on a ticker-sorted series).
* If fewer than 20 valid stocks remain, the book is flat (all weights 0).
* The engine's forced first decision is not a week-end; the same rules apply.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_TICKER = "SPY"
VOL_WINDOW = 21
MEDIAN_WINDOW = 252
FILTER_AGO = 253
NO_GAP_ROWS = 6
MOM_START_AGO = 252
MOM_END_AGO = 21
REV_AGO = 5
MIN_STOCKS = 20
LEG_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "W"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        need = max(MEDIAN_WINDOW + VOL_WINDOW, FILTER_AGO + 1)
        if SIGNAL_TICKER not in prices.columns or len(prices) < need:
            return {}

        # Volatility state from SPY.
        rets = prices[SIGNAL_TICKER].pct_change()
        vol = rets.rolling(VOL_WINDOW).std(ddof=1)
        window = vol.iloc[-MEDIAN_WINDOW:]
        if window.isna().any():
            return {}
        high_vol = float(window.iloc[-1]) > float(window.median())

        # Eligible stocks.
        stocks = prices.drop(columns=[SIGNAL_TICKER])
        valid = (
            stocks.iloc[-1].notna()
            & stocks.iloc[-(FILTER_AGO + 1)].notna()
            & stocks.iloc[-NO_GAP_ROWS:].notna().all()
        )
        stocks = stocks.loc[:, valid]

        # Signal.
        if high_vol:
            signal = stocks.iloc[-1] / stocks.iloc[-(REV_AGO + 1)] - 1.0
        else:
            signal = stocks.iloc[-(MOM_END_AGO + 1)] / stocks.iloc[-(MOM_START_AGO + 1)] - 1.0
        signal = signal.replace([np.inf, -np.inf], np.nan).dropna().sort_index()

        n = len(signal)
        if n < MIN_STOCKS:
            return {}
        k = max(1, int(math.floor(n / 10)))

        top = list(signal.sort_values(ascending=False, kind="mergesort").index[:k])
        bottom = list(signal.sort_values(ascending=True, kind="mergesort").index[:k])

        if high_vol:
            longs, shorts = bottom, top
        else:
            longs, shorts = top, bottom

        w = LEG_WEIGHT / k
        out: dict[str, float] = {str(t): float(w) for t in longs}
        for t in shorts:
            out[str(t)] = float(-w)
        return out

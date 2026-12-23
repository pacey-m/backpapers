"""Market-state-conditioned momentum long-short on S&P 500 stocks.

Paper: Cooper, I. and Maio, P. F. (2018), "New Evidence on Conditional Factor
Models", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109018001606 (first public 2015). The trading rule is our own
derivation from the paper's finding that conditioning helps most for momentum.

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time). Rebalance
   on the last session of each month.
2. For each stock compute the 12-1 momentum signal: the return from the close
   252 sessions before the decision date to the close 21 sessions before it
   (skipping the latest month). Skip stocks with missing prices in that window.
3. Rank stocks by this signal. The long leg is the top decile and the short leg
   is the bottom decile. Each leg is equally weighted.
4. Market-state instrument: SPY's return over the last 500 sessions (about 24
   months). If SPY has fewer than 500 sessions of history, use the longest
   available window with at least 252 sessions.
5. If SPY's trailing return is >= 0, scale = 1.0. Otherwise scale = 0.5.
6. Target weights: each long stock gets +scale*1.0/N_long and each short stock
   gets -scale*1.0/N_short. Gross exposure is therefore at most 2.0 and net
   exposure is zero. SPY gets weight 0. The remainder is cash.
7. The strategy is always long-short; gross exposure is halved during
   market-decline states.

Implementation notes
* Prices are adjusted closes. The close "252 sessions before" t is
  prices.iloc[-253] and the close "21 sessions before" t is prices.iloc[-22].
  A stock is skipped if any close in that span (rows -253 to -22 inclusive) is
  NaN or its starting close is not positive.
* SPY (the extra ticker) is excluded from the ranking and always gets weight 0.
* If fewer than 20 stocks have a valid signal, hold nothing (extraction note).
  Decile size = floor(n/10), at least 1.
* Ties in the ranking are broken by ticker (stable sort on the ticker-sorted
  signal), so the result is deterministic.
* lookback = 500 sessions, the most the index universe allows. The window
  therefore holds 500 SPY closes, i.e. a 499-session return: per rule 4 this is
  the longest available window (>= 252 sessions). If SPY somehow had fewer than
  253 closes the state cannot be measured and scale defaults to 1.0.
* The engine's forced first decision is not a month-end; the same rules apply.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
MOM_START = 252        # sessions before t where the formation window starts
MOM_SKIP = 21          # sessions before t where it ends (skip latest month)
STATE_WINDOW = 500     # SPY trailing-return window (sessions)
STATE_MIN = 252        # minimum acceptable window
BEAR_SCALE = 0.5
MIN_STOCKS = 20
DECILE = 10


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MOM_START + 1:
            return {}

        # 12-1 momentum on index members (exclude SPY).
        stocks = prices.drop(columns=[MARKET], errors="ignore")
        window = stocks.iloc[-(MOM_START + 1):-MOM_SKIP]
        start = window.iloc[0]
        end = window.iloc[-1]
        valid = window.notna().all() & (start > 0)
        signal = (end[valid] / start[valid] - 1.0).astype(float)
        signal = signal[pd.Series(signal).map(lambda x: x == x and abs(x) != float("inf"))]
        n = len(signal)
        if n < MIN_STOCKS:
            return {}

        ranked = signal.sort_index().sort_values(kind="mergesort")
        k = max(n // DECILE, 1)
        shorts = list(ranked.index[:k])
        longs = list(ranked.index[-k:])

        # Market state from SPY's trailing return.
        scale = 1.0
        if MARKET in prices.columns:
            spy = prices[MARKET].dropna()
            span = min(STATE_WINDOW, len(spy) - 1)
            if span >= STATE_MIN and float(spy.iloc[-(span + 1)]) > 0:
                ret = float(spy.iloc[-1]) / float(spy.iloc[-(span + 1)]) - 1.0
                scale = 1.0 if ret >= 0 else BEAR_SCALE

        out: dict[str, float] = {MARKET: 0.0}
        for t in longs:
            out[str(t)] = float(scale / len(longs))
        for t in shorts:
            out[str(t)] = float(-scale / len(shorts))
        return out

"""PEAD proxy conditioned on low event-reaction volatility.

Paper: Cao, S. S. and Narayanamoorthy, G. S. (2011), "Earnings Volatility,
Post-Earnings Announcement Drift, and Trading Frictions", Journal of Accounting
Research. doi:10.1111/j.1475-679x.2011.00425.x

Rules (meta.json "rules"):
1. Decide on the last session of each month, using the adjusted closes of that
   day's S&P 500 members plus SPY.
2. Compute daily abnormal returns for each stock as its daily return minus the
   SPY daily return.
3. Split the last 252 sessions into four blocks of 63 sessions. In each block,
   find the session with the largest absolute abnormal return and record that
   signed abnormal return as the event reaction for that quarter. This is our
   proxy for the earnings announcement reaction.
4. Surprise score = the event reaction of the most recent block (the last 63
   sessions).
5. Earnings-volatility proxy = the standard deviation of the four event
   reactions. Stocks need a full 252 sessions of history, otherwise skip them.
6. Keep only stocks in the lowest half of the earnings-volatility proxy (the
   more stable half).
7. Within that half, rank by surprise score. Long the top quintile and short the
   bottom quintile, equal-weighted. Long weights sum to +0.5 and short weights
   to -0.5, so gross exposure is 1 and the book is dollar neutral. SPY weight
   is 0.
8. Rebalance fully each month-end. Hold until the next month-end.

Implementation notes
* Simple daily returns. 252 returns need 253 closes; a stock with any missing
  (or non-finite) price or return in that window is dropped. If fewer than 253
  rows are available, or SPY has a gap, the book is flat.
* "Lowest half": the floor(n/2) stocks with the smallest proxy. The standard
  deviation is the sample standard deviation (ddof=1) of the four reactions.
* Quintile size k = floor(m/5) of the m stocks kept; top k long, bottom k
  short. If k < 5 (fewer than 5 names per leg) the book is flat (cash).
* Ties are broken deterministically by ticker (stable sorts on a
  ticker-sorted index).
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BENCH = "SPY"
WINDOW = 252
BLOCK = 63
N_BLOCKS = 4
QUANTILE = 5
MIN_LEG = 5
LEG_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {BENCH: 0.0}
        if len(prices) < WINDOW + 1 or BENCH not in prices.columns:
            return flat
        window = prices.iloc[-(WINDOW + 1):]
        rets = window.pct_change().iloc[1:]
        rets = rets.replace([np.inf, -np.inf], np.nan)
        spy = rets[BENCH]
        if spy.isna().any():
            return flat
        stocks = rets.drop(columns=[BENCH])
        valid = window.drop(columns=[BENCH]).notna().all() & stocks.notna().all()
        stocks = stocks.loc[:, valid]
        stocks = stocks.reindex(columns=sorted(stocks.columns))
        if stocks.shape[1] == 0:
            return flat

        abn = stocks.sub(spy, axis=0).to_numpy(dtype=float)        # (252, N)
        blocks = abn.reshape(N_BLOCKS, BLOCK, abn.shape[1])       # (4, 63, N)
        idx = np.abs(blocks).argmax(axis=1)                       # (4, N)
        reactions = np.take_along_axis(blocks, idx[:, None, :], axis=1)[:, 0, :]

        cols = stocks.columns
        surprise = pd.Series(reactions[-1], index=cols)
        vol = pd.Series(reactions.std(axis=0, ddof=1), index=cols)

        stable = vol.sort_values(kind="mergesort").index[: len(vol) // 2]
        s = surprise.loc[sorted(stable)]
        k = len(s) // QUANTILE
        if k < MIN_LEG:
            return flat

        longs = s.sort_values(ascending=False, kind="mergesort").index[:k]
        shorts = s.sort_values(ascending=True, kind="mergesort").index[:k]

        out: dict[str, float] = {BENCH: 0.0}
        for t in longs:
            out[str(t)] = LEG_GROSS / k
        for t in shorts:
            out[str(t)] = -LEG_GROSS / k
        return out

"""Bond-like stocks timed by the yield curve slope.

Paper: Baker, M. P. and Wurgler, J. A. (2012), "Comovement and Predictability
Relationships Between Bonds and the Cross-section of Stocks", The Review of
Asset Pricing Studies. doi:10.1093/rapstu/ras002

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date. ^TNX and ^IRX are used
   only as signals and always get weight 0.
2. Decide on the last session of each month.
3. Term spread = ^TNX close minus ^IRX close on the decision date (both quoted
   in percent).
4. Regime: 'steep' if the current term spread is above the median of the term
   spread over the previous 500 sessions (use all available history if
   shorter, but require at least 250 sessions). Otherwise 'flat'.
5. Bond-likeness score = minus the standard deviation of daily returns over the
   last 252 sessions. Drop stocks with fewer than 252 valid prices.
6. If the regime is steep: go long the quintile of stocks with the lowest
   volatility, equal weighted, total +0.5. Go short the quintile with the
   highest volatility, equal weighted, total -0.5.
7. If the regime is flat: all weights are 0 (cash).
8. The strategy is expected to be out of the market about half the time.

Implementation notes
* The index universe allows a lookback of about 500 rows, so the window holds
  the decision date plus the previous 499 sessions; the median uses those 499
  ("all available history if shorter"). At least 250 valid prior spreads are
  required, otherwise the strategy stays in cash.
* ^IRX is forward-filled when missing (extraction notes). A missing ^TNX close
  makes that day's spread NaN: it is skipped in the median, and if it is the
  decision date the strategy stays in cash. Missing signal columns -> cash.
* Volatility uses the last 252 daily close-to-close returns (the last 253
  rows); a stock is kept only if all 252 of those returns are valid (the
  simplest reading of "at least 252 valid prices" for a 252-session window).
  Returns are computed as p / p.shift(1) - 1 with no filling.
* Quintile size = floor(n / 5), requiring n >= 50 eligible stocks, else cash.
  Volatility ties are broken by ticker (stable sort on ticker-sorted input).
* The forced first decision is not a month-end; the same rules apply there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TNX = "^TNX"
IRX = "^IRX"
MIN_SPREAD_HISTORY = 250
VOL_WINDOW = 252
MIN_STOCKS = 50
LEG_TOTAL = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "^TNX", "^IRX"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {TNX: 0.0, IRX: 0.0}
        if TNX not in prices.columns or IRX not in prices.columns:
            return out

        # Regime from the term spread.
        spread = prices[TNX] - prices[IRX].ffill()
        current = spread.iloc[-1]
        history = spread.iloc[:-1].dropna()
        if pd.isna(current) or len(history) < MIN_SPREAD_HISTORY:
            return out
        if not float(current) > float(history.median()):
            return out  # flat regime: cash

        # Volatility of each stock over the last 252 daily returns.
        stocks = prices.drop(columns=[TNX, IRX]).sort_index(axis=1)
        window = stocks.iloc[-(VOL_WINDOW + 1):]
        if len(window) < VOL_WINDOW + 1:
            return out
        rets = (window / window.shift(1) - 1.0).iloc[1:]
        valid = rets.notna().sum() >= VOL_WINDOW
        vol = rets.loc[:, valid].std()
        vol = vol[np.isfinite(vol.to_numpy(dtype=float))]
        n = len(vol)
        if n < MIN_STOCKS:
            return out
        k = n // 5

        ranked = vol.sort_values(kind="mergesort")  # ties keep ticker order
        longs = ranked.index[:k]
        shorts = ranked.index[-k:]
        for t in longs:
            out[str(t)] = LEG_TOTAL / k
        for t in shorts:
            out[str(t)] = -LEG_TOTAL / k
        return out

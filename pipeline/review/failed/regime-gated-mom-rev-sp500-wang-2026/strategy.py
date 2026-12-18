"""Volatility-regime-gated momentum/reversal long-short on S&P 500 stocks.

Paper: Wang, Y. and Fan, M. (2026), "Multi-Agent Quantitative Investment
Strategies", Preprints.org. doi:10.20944/preprints202611.3057.v1
(Implemented from the abstract only; see meta.json "replication".)

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time). Decide on
   the last session of each month; trades execute at the next session's close.
2. Regime: compute SPY's 21-session realized volatility (standard deviation of
   daily returns) on the decision date. Compare it with the median of SPY's
   21-session realized volatility, computed at every session over the previous
   500 sessions. If the current value is above that median, the regime is
   'high-vol'; otherwise it is 'low-vol'.
3. Momentum agent (low-vol regime): for each member with a full price history,
   score = close 21 sessions ago divided by close 252 sessions ago, minus 1
   (12-1 momentum, skipping the latest month).
4. Reversal agent (high-vol regime): score = minus the stock's return over the
   last 21 sessions (losers score high).
5. Rank stocks by the active agent's score. Go long the top quintile in equal
   weights, totalling +0.5 of NAV, and short the bottom quintile in equal
   weights, totalling -0.5 of NAV. Gross exposure is 1 and net exposure is 0.
   SPY weight is always 0.
6. Drop stocks with missing prices over the needed window. Positions not in
   either quintile are closed. There is no stop loss.

Implementation notes
* Realized volatility is the sample standard deviation (ddof=1) of the last 21
  daily returns (22 closes). The "previous 500 sessions" are the 500 sessions
  before the decision date, excluding it; their volatilities need 521 returns,
  so lookback = 522 rows. If any of those values is unavailable, the strategy
  holds no positions (returns {}). The long lookback may start the backtest a
  little after 2018 (late start), because member prices begin in 2016.
* "Needed window": momentum needs the last 253 closes, reversal the last 22;
  a stock with any NaN or non-positive close in that window is dropped.
* Quintile size = max(floor(n / 5), 1); with fewer than 2 eligible stocks the
  book is empty. Ties are broken by ticker (alphabetical), deterministically.
* The engine's forced first decision is not a month-end; the rules are applied
  to the latest close there as on any other decision date.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "SPY"
VOL_WINDOW = 21
VOL_HISTORY = 500
SKIP = 21
MOM_WINDOW = 252
REV_WINDOW = 21
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = VOL_WINDOW + VOL_HISTORY + 1  # 522 rows

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if SIGNAL not in prices.columns or len(prices) < self.lookback:
            return {}

        # Regime from SPY realized volatility vs. its 500-session median.
        vol = prices[SIGNAL].pct_change().rolling(VOL_WINDOW).std()
        current = vol.iloc[-1]
        history = vol.iloc[-(VOL_HISTORY + 1):-1]
        if pd.isna(current) or history.isna().any():
            return {}
        high_vol = float(current) > float(history.median())

        stocks = prices.drop(columns=[SIGNAL])
        if high_vol:
            window = stocks.iloc[-(REV_WINDOW + 1):]
            ok = window.notna().all() & (window > 0).all()
            w = window.loc[:, ok]
            score = -(w.iloc[-1] / w.iloc[0] - 1.0)
        else:
            window = stocks.iloc[-(MOM_WINDOW + 1):]
            ok = window.notna().all() & (window > 0).all()
            w = window.loc[:, ok]
            score = w.iloc[-(SKIP + 1)] / w.iloc[0] - 1.0

        score = score[np.isfinite(score.to_numpy(dtype=float))]
        n = len(score)
        if n < 2:
            return {}
        k = max(int(math.floor(n / 5)), 1)

        ranked = pd.DataFrame({"score": score.to_numpy(dtype=float),
                               "ticker": score.index.astype(str)})
        ranked = ranked.sort_values(["score", "ticker"], ascending=[False, True])
        longs = list(ranked["ticker"].iloc[:k])
        shorts = list(ranked["ticker"].iloc[-k:])

        out: dict[str, float] = {}
        for t in longs:
            out[t] = SIDE_GROSS / k
        for t in shorts:
            out[t] = -SIDE_GROSS / k
        return out

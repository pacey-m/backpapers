"""Low-volatility long-short terciles on S&P 500 stocks.

Paper: Dimson, E., Marsh, P. and Staunton, M. (2017), "Factor-Based Investing:
The Long-Term Evidence", The Journal of Portfolio Management 43(5), 15-37.
doi:10.3905/jpm.2017.43.5.015

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members on that date
   and their adjusted daily closes.
2. For each stock with at least 252 sessions of history ending on the decision
   date, compute daily simple returns over the last 252 sessions and take their
   standard deviation as the volatility. Exclude stocks with missing data or
   fewer than 252 sessions of history.
3. Rank the eligible stocks by volatility. The lowest third by volatility is
   the long group; the highest third is the short group. Use N/3 rounded down
   per group, where N is the number of eligible stocks.
4. Weight each long stock at +0.5/n_long and each short stock at -0.5/n_short,
   with equal weights within each group. Total gross exposure is 1.0, net
   exposure is 0, and the middle third has zero weight.
5. Hold until the next month-end rebalance, when the portfolio is re-ranked and
   the target weights are reset. Trades execute at the next session's close.

Implementation notes
* "Daily simple returns over the last 252 sessions" is read as 252 returns,
  which need the last 253 closes. A stock is eligible only if all 253 closes
  are present (no NaN) and positive; any missing value excludes it.
* Volatility is the sample standard deviation (ddof=1); the ranking does not
  depend on the choice of ddof. Ties are broken by ticker, so the result is
  deterministic.
* lookback = 300 sessions (index universes allow at most about 500), which
  comfortably contains the 253 closes needed.
* The rules set no minimum number of eligible stocks, so none is imposed
  (the extraction notes' "at least 30" minimum is not part of the rules). Only
  in the degenerate case where the rules cannot form groups at all (window
  shorter than 253 rows, or fewer than 3 eligible stocks, so N/3 rounds to 0)
  does the strategy return None and keep the current positions.
* The engine's one forced initial decision (two sessions before OOS_START) is
  not a month-end; the same ranking is applied on that date.
* Stocks not in the long or short group get weight 0 (omitted), so any held
  stock that drops into the middle third or becomes ineligible is closed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_RETURNS = 252   # daily returns in the volatility window
SIDE_GROSS = 0.5    # gross exposure of each side


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        window = prices.iloc[-(VOL_RETURNS + 1):]
        if len(window) < VOL_RETURNS + 1:
            return None

        eligible = window.notna().all() & (window > 0).all()
        closes = window.loc[:, eligible]
        if closes.shape[1] == 0:
            return None

        rets = (closes / closes.shift(1) - 1.0).iloc[1:]
        vol = rets.std()
        vol = vol[np.isfinite(vol.to_numpy(dtype=float))]

        ranked = pd.DataFrame(
            {"vol": vol.to_numpy(dtype=float), "ticker": [str(t) for t in vol.index]}
        ).sort_values(["vol", "ticker"], kind="mergesort")
        tickers = ranked["ticker"].tolist()

        k = len(tickers) // 3
        if k == 0:
            return None

        longs = tickers[:k]
        shorts = tickers[-k:]
        out: dict[str, float] = {}
        for t in longs:
            out[t] = float(SIDE_GROSS / k)
        for t in shorts:
            out[t] = float(-SIDE_GROSS / k)
        return out

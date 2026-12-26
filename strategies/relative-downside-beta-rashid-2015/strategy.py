"""Downside-minus-upside beta long-short in S&P 500 stocks.

Paper: Rashid, A. and Hamid, F. (2015), "Downside risk analysis of returns on
the Karachi Stock Exchange", Managerial Finance.
doi:10.1108/mf-09-2014-0245

Rules (meta.json "rules"):
1. Decide on the last session of each month. The candidates are the S&P 500
   members on that date; SPY is never a candidate and its weight is always 0.
2. Take the last 253 adjusted daily closes up to and including the decision date
   and compute 252 simple daily returns for each stock and for SPY. A stock is
   eligible only if all 253 closes are present.
3. Let m be the SPY return minus its mean over the 252 days, and s the stock's
   return minus the stock's own mean over the same 252 days.
4. Downside beta: over the days with m < 0, the sum of s*m divided by the sum
   of m*m.
5. Upside beta: over the days with m > 0, the sum of s*m divided by the sum of
   m*m.
6. The signal is downside beta minus upside beta. Rank the eligible stocks by
   the signal, breaking ties alphabetically by ticker.
7. Let n be the number of eligible stocks divided by 5, rounded down. Go long
   the n stocks with the highest signal, each with weight +1.0/n, and short the
   n stocks with the lowest signal, each with weight -1.0/n (gross exposure
   2.0, net 0).
8. All other stocks get weight 0. If fewer than 100 stocks are eligible, hold no
   positions. Positions are kept until the next month-end decision.

Implementation notes
* There is a single ranking, from highest to lowest signal, with ties in ticker
  order. The longs are its first n names and the shorts its last n.
* A stock whose downside or upside beta is not finite is skipped and does not
  count as eligible.
* If SPY lacks any of the 253 closes, or has no down days or no up days, no beta
  can be computed and no positions are held.
* The engine's one forced initial decision, which is not a month-end, is treated
  like any other decision date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
CLOSES = 253
QUANTILES = 5
MIN_ELIGIBLE = 100


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < CLOSES or MARKET not in prices.columns:
            return {}
        window = prices.iloc[-CLOSES:]
        if window[MARKET].isna().any():
            return {}

        stocks = sorted(t for t in window.columns if t != MARKET)
        closes = window[stocks].dropna(axis=1, how="any")
        if closes.shape[1] < MIN_ELIGIBLE:
            return {}

        market_close = window[MARKET].to_numpy(dtype=float)
        market_ret = market_close[1:] / market_close[:-1] - 1.0
        m = market_ret - market_ret.mean()

        stock_close = closes.to_numpy(dtype=float)
        stock_ret = stock_close[1:] / stock_close[:-1] - 1.0
        s = stock_ret - stock_ret.mean(axis=0)

        down = m < 0.0
        up = m > 0.0
        down_var = float((m[down] ** 2).sum())
        up_var = float((m[up] ** 2).sum())
        if down_var <= 0.0 or up_var <= 0.0:
            return {}

        downside_beta = (s[down] * m[down][:, None]).sum(axis=0) / down_var
        upside_beta = (s[up] * m[up][:, None]).sum(axis=0) / up_var
        signal = pd.Series(downside_beta - upside_beta, index=closes.columns)
        signal = signal[np.isfinite(downside_beta) & np.isfinite(upside_beta)]
        if len(signal) < MIN_ELIGIBLE:
            return {}

        # The index is already alphabetical, so a stable sort keeps ties in ticker order.
        ranked = signal.sort_values(ascending=False, kind="stable")
        n = len(ranked) // QUANTILES
        target = {t: 1.0 / n for t in ranked.index[:n]}
        target.update({t: -1.0 / n for t in ranked.index[-n:]})
        return target

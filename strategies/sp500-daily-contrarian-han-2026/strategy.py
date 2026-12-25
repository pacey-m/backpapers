"""One-day cross-sectional reversal in S&P 500 stocks.

Paper: Han, W. and Qu, L. (2026), "Sparse Autoencoders as Implicit
Diversification Regularisers for Cross-Sectional Cryptocurrency Returns",
7th ACM International Conference on AI in Finance (ICAIF '26).
doi:10.1145/3858063.3858690, arXiv:2610.39205

Rules (meta.json "rules"):
1. Decide at the close of every session, using the S&P 500 members on that date.
2. For each member with a valid adjusted close both on the decision date and on
   the previous session, compute the one-day return: the decision date's close
   divided by the previous close, minus 1. Members missing either price are
   left out.
3. Rank the eligible stocks by this return from lowest to highest, breaking ties
   by ticker in alphabetical order. Let N be the number of eligible stocks and
   n = floor(N / 5).
4. Go long the n stocks with the lowest returns, each with weight +1/n, so the
   long leg totals +100% of NAV.
5. Go short the n stocks with the highest returns, each with weight -1/n, so the
   short leg totals -100% of NAV.
6. Every other stock has weight 0, including positions held from earlier days
   that are no longer selected. The portfolio is dollar-neutral with gross
   exposure 2.
7. Rebalance fully every day. If fewer than 50 stocks are eligible, hold no
   positions.

Implementation notes
* Only the last two rows of the price window are used, with no forward-filling.
  A valid close is a finite, positive number.
* Ties are broken by ordering the tickers alphabetically and then applying a
  stable sort on the returns.
* Each leg is scaled by (1 - 1e-9) so that floating-point rounding cannot push
  gross exposure above 2.
* Every call returns a full target portfolio (never "no change"). Tickers left
  out of the dict get weight 0, and an empty dict means no positions.
* The signal uses the close of the decision date; the engine executes the trade
  at the next session's close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

QUANTILES = 5
MIN_ELIGIBLE = 50
LEG_GROSS = 1.0 - 1e-9


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < 2:
            return {}

        previous = prices.iloc[-2]
        close = prices.iloc[-1]
        valid = (
            np.isfinite(previous)
            & np.isfinite(close)
            & (previous > 0.0)
            & (close > 0.0)
        )
        returns = close[valid] / previous[valid] - 1.0

        eligible = len(returns)
        if eligible < MIN_ELIGIBLE:
            return {}

        ranked = returns.sort_index().sort_values(kind="stable")
        count = eligible // QUANTILES
        weight = LEG_GROSS / count

        targets = {ticker: float(weight) for ticker in ranked.index[:count]}
        targets.update({ticker: float(-weight) for ticker in ranked.index[-count:]})
        return targets

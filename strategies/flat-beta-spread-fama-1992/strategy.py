"""Flat beta-return line: beta-neutral low-minus-high beta stocks.

Paper: Fama, E. F. and French, K. R. (1992), "The Cross-Section of Expected Stock
Returns", The Journal of Finance 47(2), 427-465. doi:10.2307/2329112

Rules (meta.json "rules"):
1. On the last session of each month, take the S&P 500 members as of that date.
   SPY is the market proxy and always receives a weight of 0.
2. Use the last 501 daily adjusted closes up to and including the decision date
   (500 daily simple returns), or all that are available if fewer. Do not fill
   missing prices: a return is missing if either of its two closes is missing.
3. For each member, regress its daily return by ordinary least squares, with an
   intercept, on SPY's return of the same day and SPY's return of the previous
   day. Its beta is the sum of the two slopes. Use only days on which the stock
   return and both SPY returns exist.
4. A stock is eligible only if it has at least 250 such days, has a close on the
   decision date and has a finite beta. If fewer than 100 stocks are eligible,
   set all weights to 0.
5. Sort the eligible stocks by beta. Let n be the number of eligible stocks
   divided by 10, rounded down. The long group is the n stocks with the lowest
   beta and the short group is the n stocks with the highest beta.
6. For each group, compute the equal-weighted average beta of its stocks, then
   shrink it toward 1 for sizing: sizing beta = 0.6 x average beta + 0.4 x 1.
   Floor each sizing beta at 0.25. Call the results bL (long group) and bH
   (short group).
7. Set k = min(1, 2 / (1/bL + 1/bH)). The total long notional is L = k / bL and
   the total short notional is S = k / bH. Each side then carries the same beta
   exposure k, so the estimated net beta is zero and gross exposure is at most 2.
8. Give each stock in the long group a weight of +L/n and each stock in the short
   group a weight of -S/n. All other stocks and SPY have weight 0.
9. Hold until the next month-end, then recompute everything. The long side is
   normally larger in dollars than the short side.

Implementation notes
* Returns are close / previous close - 1 with no forward fill. The lagged market
  return is SPY's return shifted by one session, so 501 closes give at most 499
  regression days.
* Ties in beta are broken by ticker name.
* The engine's one forced initial decision, before OOS_START, is not a
  month-end; the same calculation is applied to the data available then.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
WINDOW_CLOSES = 501
MIN_DAYS = 250
MIN_ELIGIBLE = 100
GROUP_DIVISOR = 10
SHRINK = 0.6
BETA_FLOOR = 0.25
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = WINDOW_CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        betas = self._betas(prices.iloc[-WINDOW_CLOSES:])
        if len(betas) < MIN_ELIGIBLE:
            return {}

        ranked = sorted(betas, key=lambda ticker: (betas[ticker], ticker))
        n = len(ranked) // GROUP_DIVISOR
        longs = ranked[:n]
        shorts = ranked[-n:]

        long_beta = self._sizing_beta([betas[t] for t in longs])
        short_beta = self._sizing_beta([betas[t] for t in shorts])
        k = min(1.0, MAX_GROSS / (1.0 / long_beta + 1.0 / short_beta))
        long_weight = float(k / long_beta / n)
        short_weight = float(-k / short_beta / n)

        target = {ticker: long_weight for ticker in longs}
        target.update({ticker: short_weight for ticker in shorts})
        return target

    @staticmethod
    def _sizing_beta(group: list[float]) -> float:
        average = sum(group) / len(group)
        return max(SHRINK * average + (1.0 - SHRINK), BETA_FLOOR)

    @staticmethod
    def _betas(closes: pd.DataFrame) -> dict[str, float]:
        """Sum of the same-day and lagged SPY slopes for each eligible stock."""
        returns = closes / closes.shift(1) - 1.0
        market = returns[MARKET]
        design = np.column_stack(
            [
                np.ones(len(closes)),
                market.to_numpy(dtype=float),
                market.shift(1).to_numpy(dtype=float),
            ]
        )
        market_ok = np.isfinite(design).all(axis=1)
        stock_returns = returns.to_numpy(dtype=float)
        last_close = closes.iloc[-1]

        betas: dict[str, float] = {}
        for column, ticker in enumerate(closes.columns):
            if ticker == MARKET or not np.isfinite(last_close[ticker]):
                continue
            stock = stock_returns[:, column]
            valid = market_ok & np.isfinite(stock)
            if int(valid.sum()) < MIN_DAYS:
                continue
            coef = np.linalg.lstsq(design[valid], stock[valid], rcond=None)[0]
            beta = float(coef[1] + coef[2])
            if np.isfinite(beta):
                betas[ticker] = beta
        return betas

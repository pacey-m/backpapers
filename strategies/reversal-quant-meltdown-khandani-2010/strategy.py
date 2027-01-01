"""Daily dollar-neutral contrarian stock portfolio (quant meltdown).

Paper: Khandani, A. E. and Lo, A. W. (2011), "What happened to the quants in
August 2007? Evidence from factors and transactions data", Journal of Financial
Markets 14(1), 1-46. doi:10.1016/j.finmar.2010.07.005

Rules (meta.json "rules"):
1. On every session t, take the stocks that are S&P 500 members on that date and
   have an adjusted close on both session t and session t-1. Call their number N.
2. For each of these stocks, compute its one-day simple return
   R_i = close(t) / close(t-1) - 1.
3. Compute the market return R_m as the equal-weighted average of R_i over the
   same N stocks.
4. Give each stock a raw weight of -(R_i - R_m) / N: stocks below the average are
   bought and stocks above it are shorted, in proportion to the distance from the
   average. All N stocks are used, with no ranking cut-off, filter or volatility
   scaling.
5. Divide every raw weight by half the sum of the absolute raw weights, so that
   the long positions total +100% of NAV and the short positions total -100%
   (gross exposure 200%). If that sum is zero, hold nothing.
6. Rebalance every session: the new weights fully replace the previous ones, so
   each portfolio is held for one day. Stocks that are no longer eligible are
   closed.

Implementation notes
* The columns of ``prices`` are the index members on the decision date. Sessions
  t-1 and t are the last two rows. A stock missing either close is not eligible
  (no forward-filling) and gets weight 0.
* Every column gets an explicit weight, so a held stock that is no longer
  eligible is closed. The engine sells stocks that have left the index.
* The scaled weights are multiplied by 0.999999 so that floating-point rounding
  cannot push gross exposure above the 200% limit.
* With fewer than two rows, no eligible stock or a zero sum of absolute raw
  weights, all weights are 0.
* The engine fills each portfolio at the close of session t+1.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

GROSS_SHRINK = 0.999999


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 2

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in prices.columns}
        if len(prices) < 2:
            return target

        closes = prices.iloc[-2:].dropna(axis=1)
        count = closes.shape[1]
        if count == 0:
            return target

        returns = closes.iloc[1] / closes.iloc[0] - 1.0
        raw = -(returns - returns.mean()) / count
        half_gross = float(raw.abs().sum()) / 2.0
        if half_gross <= 0.0:
            return target

        scaled = raw / half_gross * GROSS_SHRINK
        target.update({ticker: float(weight) for ticker, weight in scaled.items()})
        return target

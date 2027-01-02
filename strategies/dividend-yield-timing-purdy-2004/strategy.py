"""Dividend/price regression timing of the US stock market.

Paper: Purdy, D. (2004), "A Dividend Yield-based Trading Rule with Industry
Data", Summit (Simon Fraser University).
https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/10127/etd0482.pdf

Rules (meta.json "rules"):
1. Decide on the last session of each month. Take month-end closes of the
   S&P 500 total-return index (^SP500TR, TR) and price index (^GSPC, P). The
   first close available in 2015 stands in for the December 2014 month-end
   (our choice).
2. Predictor: the dividend of month m is
   P[m-1] * (TR[m]/TR[m-1] - P[m]/P[m-1]). D[m] is the sum of the last 12
   monthly dividends, and Y[m] = D[m] / P[m] (trailing annual dividend over the
   current price). The first Y is at the end of December 2015.
3. The forecast variable is the simple (arithmetic) monthly total return of the
   market, r[m] = TR[m]/TR[m-1] - 1.
4. At the month-end t, fit by ordinary least squares r[s+1] = A + B * Y[s] over
   the 96 most recent completed pairs (s = t-96 to t-1). This is a rolling
   window. Hold nothing until 96 pairs exist; the first decision is at the end
   of December 2023.
5. Forecast next month's return as E = A + B * Y[t].
6. The risk-free return for the next month is the latest ^IRX close on or before
   the decision date, divided by 100 and then by 12 (our choice of proxy for the
   30-day T-bill).
7. If E is greater than the risk-free return, hold 100% SPY; otherwise hold
   100% BIL. The weights apply until the next month-end decision. The paper does
   not state how often the rule is out of stocks.

Implementation notes
* The full history is used (expanding = True), so the December 2014 stand-in is
  always the first 2015 close.
* lookback = 2260 sessions is about what the first decision (end of December
  2023) needs, so the backtest does not start with years in cash.
* Month-end closes are the last close of each calendar month. On a decision that
  is not a month-end (the engine's forced first decision), the unfinished month
  is dropped, so the forecast is the one from the last completed month-end. The
  ^IRX value is still the latest on or before the decision date.
* Missing ^IRX values are forward-filled. Slightly negative monthly dividend
  estimates are kept as they are.
* ^SP500TR, ^GSPC and ^IRX are signals only and are never held.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TOTAL_RETURN = "^SP500TR"
PRICE = "^GSPC"
BILL_YIELD = "^IRX"
STOCKS = "SPY"
CASH = "BIL"
FIRST_DATE = pd.Timestamp("2015-01-01")
DIVIDEND_MONTHS = 12
REGRESSION_PAIRS = 96


class Strategy(BaseStrategy):
    universe = ["SPY", "BIL", "^SP500TR", "^GSPC", "^IRX"]
    rebalance = "M"
    lookback = 2260
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        nothing = {STOCKS: 0.0, CASH: 0.0}
        indices = prices.loc[prices.index >= FIRST_DATE, [TOTAL_RETURN, PRICE]]
        monthly = indices.groupby(indices.index.to_period("M")).last()
        if not ctx.is_month_end:
            monthly = monthly.iloc[:-1]
        # r needs one value per month; Y starts after 12 of them; each pair needs the next r.
        if len(monthly) < DIVIDEND_MONTHS + REGRESSION_PAIRS:
            return nothing

        # The first 2015 close stands in for the December 2014 month-end.
        base = indices.bfill().iloc[0]
        tr = np.concatenate(([base[TOTAL_RETURN]], monthly[TOTAL_RETURN].to_numpy(dtype=float)))
        price = np.concatenate(([base[PRICE]], monthly[PRICE].to_numpy(dtype=float)))

        total_return = tr[1:] / tr[:-1] - 1.0
        price_return = price[1:] / price[:-1] - 1.0
        dividend = price[:-1] * (total_return - price_return)
        trailing = pd.Series(dividend).rolling(DIVIDEND_MONTHS).sum().to_numpy()
        dividend_yield = trailing / price[1:]

        x = dividend_yield[-REGRESSION_PAIRS - 1:-1]
        y = total_return[-REGRESSION_PAIRS:]
        x_dev = x - x.mean()
        sum_squares = float((x_dev ** 2).sum())
        if not sum_squares > 0.0:
            return nothing
        slope = float((x_dev * (y - y.mean())).sum()) / sum_squares
        intercept = float(y.mean()) - slope * float(x.mean())
        forecast = intercept + slope * float(dividend_yield[-1])

        bill = prices[BILL_YIELD].dropna()
        if bill.empty or not np.isfinite(forecast):
            return nothing
        risk_free = float(bill.iloc[-1]) / 100.0 / 12.0

        if forecast > risk_free:
            return {STOCKS: 1.0, CASH: 0.0}
        return {STOCKS: 0.0, CASH: 1.0}

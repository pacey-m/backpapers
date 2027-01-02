"""WTI crude futures: 14-month average crossover or momentum extreme.

Paper: Gurrib, I., Starkova, O. and Hamdan, D. (2024), "Trading Momentum in the
U.S. Crude Oil Futures Market", International Journal of Energy Economics and
Policy 14(5), 593-604. doi:10.32479/ijeep.16520

Rules (meta.json "rules"):
1. Trade only CL=F (front WTI futures). Decide on the last session of each
   month, using month-end closes of the back-adjusted series from all history
   available up to that date. Trades execute at the next session's close.
2. Rate of change: ROC(t) = P(t) / P(t-14) - 1, where P is the month-end close
   and t counts months. The overbought level is +0.40 and the oversold level is
   -0.40.
3. Moving average: SMA14(t) is the simple average of the 14 month-end closes
   from t-13 to t, including the current one (our choice).
4. A buy signal occurs in month t if the price crosses above its average
   (P(t-1) <= SMA14(t-1) and P(t) > SMA14(t)), or if ROC crosses under the
   oversold level (ROC(t-1) >= -0.40 and ROC(t) < -0.40). Either condition is
   enough.
5. A sell signal occurs in month t if the price crosses below its average
   (P(t-1) >= SMA14(t-1) and P(t) < SMA14(t)), or if ROC crosses over the
   overbought level (ROC(t-1) <= 0.40 and ROC(t) > 0.40). Either condition is
   enough. If a month has both a buy and a sell signal, ignore both; two signals
   in the same direction in one month count as one (our choice).
6. An opposite signal closes every open unit and opens one unit in the new
   direction. With no signal the position is kept. The state is rebuilt by
   running through all months in order; before the first signal the portfolio
   is in cash.
7. A repeated signal in the same direction adds one more unit. One unit is 50%
   of NAV in notional, with at most 4 units (200% of NAV); further
   same-direction signals change nothing (unit size and cap are our choice). The
   weight is the direction (+1 long, -1 short) times the number of units times
   0.5, reset to that target at each month-end. After the first signal the
   strategy is always long or short.

Implementation notes
* expanding = True: the state is rebuilt on every call from the first price.
* Month-end closes are the last available close of each calendar month up to and
  including the decision date. On the engine's forced initial decision, which is
  not a month-end, the latest close stands in for the current month's.
* The average crossover is first evaluated at the 15th month-end and the ROC
  crossing at the 16th, when their inputs for both t-1 and t exist.
* lookback = 340 sessions (about 16 months) is what both conditions need.
* The target is returned at every month-end, so the exposure is reset even when
  there is no new signal. Only ratios and comparisons of prices are used.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "CL=F"
ROC_MONTHS = 14
SMA_MONTHS = 14
OVERBOUGHT = 0.40
OVERSOLD = -0.40
UNIT_WEIGHT = 0.5
MAX_UNITS = 4


class Strategy(BaseStrategy):
    universe = ["CL=F"]
    rebalance = "M"
    lookback = 340
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices[TICKER].groupby(prices.index.to_period("M")).last().dropna()
        close = month_end.to_numpy(dtype=float)
        sma = month_end.rolling(SMA_MONTHS).mean().to_numpy(dtype=float)

        direction = 0
        units = 0
        for t in range(SMA_MONTHS, len(close)):
            buy = bool(close[t - 1] <= sma[t - 1] and close[t] > sma[t])
            sell = bool(close[t - 1] >= sma[t - 1] and close[t] < sma[t])
            if t > ROC_MONTHS:
                roc_prev = close[t - 1] / close[t - 1 - ROC_MONTHS] - 1.0
                roc = close[t] / close[t - ROC_MONTHS] - 1.0
                buy = buy or bool(roc_prev >= OVERSOLD and roc < OVERSOLD)
                sell = sell or bool(roc_prev <= OVERBOUGHT and roc > OVERBOUGHT)

            if buy == sell:  # no signal, or conflicting signals
                continue
            signal = 1 if buy else -1
            if signal == direction:
                units = min(units + 1, MAX_UNITS)
            else:
                direction = signal
                units = 1

        return {TICKER: float(direction * units * UNIT_WEIGHT)}

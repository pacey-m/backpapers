"""10-day moving average timing on the S&P 500.

Paper: Parveen Kumar, N. K. (2026), "Backtest Validator: a test battery for
killing false positives in trading-signal research", Zenodo.
doi:10.5281/zenodo.25536055

Rules (meta.json "rules"):
1. Every NYSE session, decide one minute before the close (close-1), so that the
   order fills at that session's close.
2. Compute the 10-day simple moving average of SPY as the mean of 10 prices:
   SPY's price at the decision time, standing in for today's close, and the
   closes of the 9 previous sessions (including today in the window is our
   choice).
3. If SPY's price at the decision time is strictly above this average, set the
   SPY weight to 100% of NAV and the BIL weight to zero.
4. Otherwise set the SPY weight to zero and hold 100% of NAV in BIL, which stands
   in for the 3-month T-bill cash return; there are no short positions. The rule
   is expected to be out of the stock market roughly 40% of the time (our
   estimate).
5. Apply no volatility scaling, stop-loss or other filter: the portfolio is
   always entirely in SPY or entirely in BIL (our choice; the paper mentions no
   overlay for this rule).

Implementation notes
* 1-minute bars are used so that the price at the decision time is the bar ending
  one minute before the close. Early-close days use their own close-1.
* A previous session's close is the last 1-minute SPY bar of that day. All 10
  prices come from the same window, so they share one adjustment basis.
* lookback = 3900 one-minute bars: enough for the bars of the decision day plus
  9 full previous sessions of 390 minutes. This is well above the usual size for
  an intraday window, but the signal needs it.
* With fewer than 9 previous closes available, hold 100% BIL. A tie (price equal
  to the average) also means BIL.
* If the position already matches the target, return None (no trade).
* Only SPY is used for the signal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 10
SIGNAL = "SPY"
CASH = "BIL"


class Strategy(BaseStrategy):
    universe = ["SPY", "BIL"]
    rebalance = "I"
    decision_times = ["close-1"]
    bar = "1Min"
    lookback = 3900

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        spy = prices[SIGNAL].dropna()
        # Last price of each session: previous closes, then the decision-time price.
        daily = spy.groupby(spy.index.normalize()).last()

        target = CASH
        if len(daily) >= SMA_DAYS:
            window = daily.iloc[-SMA_DAYS:]
            if float(window.iloc[-1]) > float(window.mean()):
                target = SIGNAL

        if set(ctx.holdings) == {target}:
            return None
        return {t: (1.0 if t == target else 0.0) for t in self.universe}

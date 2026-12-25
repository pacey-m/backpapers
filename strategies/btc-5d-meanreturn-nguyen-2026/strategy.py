"""Bitcoin 5-day mean-return momentum rule.

Paper: Nguyen, T. B., Nguyen, V. T. and Nguyen, A. T. (2026), "Do short-term
momentum profits survive realised bid-ask spreads? Evidence from the Vietnamese
physical gold market", Journal of Economic and Banking Studies 6(3), 17-26.
doi:10.59276/2734-9853/jebs.bav.1563

Rules (meta.json "rules"):
1. Universe: BTC-USD only, on the crypto 24/7 calendar (every UTC day is a
   session closing at 24:00 UTC). Decide every day.
2. Signal: on each session close t, compute the mean of the last 5 daily log
   returns of BTC-USD (equivalently, positive if close[t] > close[t-5]).
3. If the 5-day mean return is strictly positive, the target weight is +1.0 in
   BTC-USD; otherwise the target weight is 0 (cash, earning nothing). No
   shorting, no leverage.
4. The engine fills the target at the next session's close. Weight changes only
   when the signal flips.
5. Expected to be out of the market roughly 45% of the time, with frequent
   flips (dozens of round trips a year).

Implementation notes
* The mean of the last 5 log returns is ln(close[t] / close[t-5]) / 5, so the
  signal is positive iff close[-1] > close[-6] (6 closes needed).
* Fewer than 6 valid closes (or a NaN / non-positive price) means no signal:
  target weight 0.
* Rule 4: when the current holding (from ctx.holdings) already matches the
  target, return None so nothing is traded.
* lookback = 10 days (only 6 closes are needed).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
WINDOW = 5
LONG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD"]
    rebalance = "D"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER]
        target = 0.0
        if len(closes) >= WINDOW + 1:
            now = float(closes.iloc[-1])
            then = float(closes.iloc[-(WINDOW + 1)])
            if (math.isfinite(now) and math.isfinite(then)
                    and now > 0.0 and then > 0.0):
                mean_log_ret = math.log(now / then) / WINDOW
                if mean_log_ret > 0.0:
                    target = LONG_WEIGHT

        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if held == (target > 0.0):
            return None
        return {TICKER: target}

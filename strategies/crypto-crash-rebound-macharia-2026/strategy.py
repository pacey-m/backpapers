"""Crypto rebound after a one-day crash.

Paper: Macharia, D. (2026), "The Merchant's Ledger of the Market: What One
Caravan, Two Machines and Four Million Tests Learned About Price, Crowds and
Time", Zenodo. doi:10.5281/zenodo.25613656

Rules (meta.json "rules"):
1. Decide every day (UTC close) for each of the twelve coins separately.
2. Compute daily simple returns from daily closes:
   r(t) = close(t) / close(t-1) - 1.
3. For each day t, the coin's volatility s(t) is the sample standard deviation
   (ddof = 1) of its 30 daily returns from t-30 to t-1, so day t itself is
   excluded. All 30 returns and r(t) must be available, otherwise there is no
   signal for that coin on that day.
4. A crash signal occurs on day t when r(t) <= -2.5 * s(t).
5. A coin is active on decision date t if it had a crash signal on day t, t-1
   or t-2. A new signal while the coin is already active therefore extends the
   holding period.
6. Each active coin gets a long weight of exactly 1/12 of NAV; every other coin
   gets 0. There are no short positions and no leverage, and the unused capital
   stays in cash.
7. If the set of active coins on date t is the same as the set on the previous
   day, return no change. Otherwise return the full target weights (1/12 for
   each active coin, 0 for the rest).
8. Orders execute at the next day's close, so an isolated signal is held for
   three days, from the close of t+1 to the close of t+4.
9. There is no stop-loss or profit target. Large falls are uncommon, so the
   strategy is expected to be entirely in cash on most days, well over two
   thirds of the time.

Implementation notes
* The function is stateless: signals for days t-3..t are rebuilt from the price
  window. Days t-2..t give the active set on t; days t-3..t-1 give the previous
  day's set.
* A missing close is not forward-filled: the returns that depend on it are
  missing, so there is no signal. A zero or missing s(t) also gives no signal.
* Start-up reading of rule 7: if coins are active but no position is held at
  all (the engine's first decision), the target weights are returned even when
  the active set is unchanged from the previous day.
* lookback = 35 days: s(t-3) needs the 30 returns t-33..t-4, hence closes from
  t-34 to t.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 30
CRASH_MULTIPLE = 2.5
ACTIVE_DAYS = 3
COIN_WEIGHT = 1.0 / 12.0


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD",
        "ETH-USD",
        "XRP-USD",
        "LTC-USD",
        "BCH-USD",
        "ADA-USD",
        "XLM-USD",
        "TRX-USD",
        "BNB-USD",
        "LINK-USD",
        "DOGE-USD",
        "ETC-USD",
    ]
    rebalance = "D"
    lookback = 35

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[self.universe]
        returns = closes / closes.shift(1) - 1.0
        # Shifted by one day so that s(t) excludes r(t).
        vol = returns.rolling(VOL_WINDOW, min_periods=VOL_WINDOW).std(ddof=1).shift(1)
        # Comparisons with NaN are False, so missing data gives no signal.
        crash = (returns <= -CRASH_MULTIPLE * vol) & (vol > 0.0)

        active = crash.iloc[-ACTIVE_DAYS:].any()
        previous = crash.iloc[-ACTIVE_DAYS - 1:-1].any()

        unchanged = bool((active == previous).all())
        starting_up = bool(active.any()) and not ctx.holdings
        if unchanged and not starting_up:
            return None
        return {t: (COIN_WEIGHT if bool(active[t]) else 0.0) for t in self.universe}

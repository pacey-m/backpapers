"""20-day moving average timing on altcoins.

Paper: Grobys, K., Ahmed, S. and Sapkota, N. (2020), "Technical trading rules
in the cryptocurrency market", Finance Research Letters 32, 101396.
doi:10.1016/j.frl.2019.101396

Rules (meta.json "rules"):
1. Universe: eight coins traded against the US dollar: XRP, LTC, ETH, DOGE,
   PPC (Peercoin), BTS (BitShares), XLM (Stellar) and NMC (Namecoin). These are
   the ten coins of the paper's primary sample, which excludes Bitcoin, without
   NXT and MaidSafeCoin, which lack usable price history. Each coin is judged on
   its own prices.
2. Every day, for each coin, take the natural log of the daily close. The short
   average is today's log close itself. The long average is the simple mean of
   the log closes of the last 20 days, today included.
3. A coin's buy signal is on when today's log close is strictly above its
   20-day mean of log closes, and off otherwise.
4. Long only: a coin is held for as long as its signal stays on and is sold to
   cash on the first day the signal is off. No short positions, stops or other
   filters. A coin is expected to be out of the market roughly half of the time.
5. Equal weights: with N coins that have the needed price history that day
   (normally 8), each coin with its signal on gets 1/N of NAV and each coin with
   its signal off leaves its 1/N in cash. No leverage or volatility scaling (the
   fixed 1/N slices, reset daily, and the treatment of missing coins are our
   choice).
6. Signals are evaluated and weights reset on every calendar day from the daily
   close; the resulting orders fill at the next day's close (the one-day
   execution delay is our choice).

Implementation notes
* A coin has the needed history, and counts towards N, only if it has a positive,
  non-missing close on the decision date and on each of the previous 19 calendar
  days. Otherwise its weight is 0 and it is left out of N. Nothing is
  forward-filled. If N is 0, everything is cash.
* "Log close above its mean" is computed as the mean of (today's log close minus
  each of the 20 log closes) being positive. This is the same condition, and an
  unchanged price gives exactly zero, so a tie is reliably "off".
* The full target weight vector is returned every day, so the 1/N slices are
  reset daily.
* Crypto runs on the calendar-day calendar, so 20 rows are 20 calendar days.
  The one-day execution delay is applied by the engine.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MA_DAYS = 20


class Strategy(BaseStrategy):
    universe = ["XRP-USD", "LTC-USD", "ETH-USD", "DOGE-USD", "PPC-USD", "BTS-USD", "XLM-USD", "NMC-USD"]
    rebalance = "D"
    lookback = MA_DAYS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        if len(prices) < MA_DAYS:
            return target

        window = prices[self.universe].iloc[-MA_DAYS:].to_numpy(dtype=float)
        usable = (np.isfinite(window) & (window > 0.0)).all(axis=0)
        count = int(usable.sum())
        if count == 0:
            return target

        logs = np.log(window[:, usable])
        signal_on = (logs[-1] - logs).mean(axis=0) > 0.0

        names = [ticker for ticker, ok in zip(self.universe, usable) if ok]
        for ticker, is_on in zip(names, signal_on):
            if is_on:
                target[ticker] = 1.0 / count
        return target

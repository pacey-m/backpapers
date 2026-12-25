"""Government bond timing with term spread and inverse relative wealth.

Paper: Ilmanen, A. S. (1995), "Time-Varying Expected Returns in International
Bond Markets", The Journal of Finance. doi:10.2307/2329416

Rules (meta.json "rules"):
1. Decide on the last session of each month. All signals use month-end values:
   the last available value in each calendar month, up to and including the
   decision date. Yield indices are forward-filled over missing days.
2. Term spread: at each month-end, the ^TNX value (10-year yield, percent) minus
   the ^IRX value (3-month bill rate, percent).
3. Term spread signal: +1 if the current month-end spread is above the simple
   average of the last 20 month-end spreads (including the current one),
   otherwise -1.
4. Inverse relative wealth: for a month-end t, take the ACWI closes of the 12
   month-ends before t, weight the one k months before t by 0.9^(k-1) for
   k = 1..12, divide the weighted sum by the sum of the weights, and divide this
   weighted average by the ACWI close at month-end t.
5. Wealth signal: +1 if the current inverse relative wealth is above the simple
   average of the last 20 month-end values of inverse relative wealth (including
   the current one), otherwise -1. This needs 32 month-ends of ACWI.
6. Bond position = (term spread signal + wealth signal) / 2, which is +1, 0 or -1.
7. Set the IEF weight to 0.5 times the bond position and the BNDX weight to 0.5
   times the bond position. A position of +1 is 100% long bonds, -1 is 100%
   short, and 0 is all cash. ACWI, ^TNX and ^IRX always have weight 0.
8. If there is not enough history for either signal, hold no position.
9. The portfolio is expected to be flat or short for well over half of the time.

Implementation notes
* Month-ends are the last value of each calendar month in the window, after
  forward-filling ^TNX, ^IRX and ACWI. The decision date is the current
  month-end. (At the engine's forced initial decision, which is not a month-end,
  the latest value stands in for it.)
* A value equal to its average gives a signal of -1.
* If IEF or BNDX has no price on the decision date, it gets weight 0 and the
  other stays at 0.5 times the position.
* Rule 9 describes the expected behaviour and adds no trading condition.
* lookback = 700 sessions (about 33 months) covers the 32 month-ends needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BOND_TICKERS = ["IEF", "BNDX"]
SIGNAL_TICKERS = ["ACWI", "^TNX", "^IRX"]
AVERAGE_MONTHS = 20
WEALTH_MONTHS = 12
DECAY = 0.9
SLEEVE = 0.5


class Strategy(BaseStrategy):
    universe = ["IEF", "BNDX", "ACWI", "^TNX", "^IRX"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {ticker: 0.0 for ticker in BOND_TICKERS}

        filled = prices[SIGNAL_TICKERS].ffill()
        month_end = filled.groupby(filled.index.to_period("M")).last()

        spread = (month_end["^TNX"] - month_end["^IRX"]).dropna()
        wealth = month_end["ACWI"].dropna()
        wealth_needed = AVERAGE_MONTHS + WEALTH_MONTHS
        if len(spread) < AVERAGE_MONTHS or len(wealth) < wealth_needed:
            return flat

        recent_spread = spread.iloc[-AVERAGE_MONTHS:]
        spread_signal = 1.0 if recent_spread.iloc[-1] > recent_spread.mean() else -1.0

        closes = wealth.to_numpy(dtype=float)[-wealth_needed:]
        # decay[0] applies to the month-end one month before t (k = 1).
        decay = DECAY ** np.arange(WEALTH_MONTHS)
        inverse_wealth = np.array([
            np.dot(decay, closes[i - WEALTH_MONTHS:i][::-1]) / decay.sum() / closes[i]
            for i in range(WEALTH_MONTHS, wealth_needed)
        ])
        wealth_signal = 1.0 if inverse_wealth[-1] > inverse_wealth.mean() else -1.0

        position = (spread_signal + wealth_signal) / 2.0
        today = prices.iloc[-1]
        return {
            ticker: (SLEEVE * position if pd.notna(today[ticker]) else 0.0)
            for ticker in BOND_TICKERS
        }

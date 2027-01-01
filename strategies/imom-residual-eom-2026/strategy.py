"""Intermediate-horizon momentum, months 12 to 7 (S&P 500 long-short).

Paper: Eom, C. (2026), "Cross-Sectional Momentum and Idiosyncratic Momentum:
Different Portfolios, Same Phenomenon", Korean Journal of Financial Studies
55(6), 559-634. doi:10.2139/ssrn.7766358

Rules (meta.json "rules"):
1. On the last session of each month (the end of month t-1, where t is the
   coming holding month), take the S&P 500 members on that date. Keep only
   stocks with prices for the whole window from the month-end of month t-13 to
   the decision date, and with a non-zero daily return on at least 50% of the
   sessions both over months t-12 to t-1 and within month t-1.
2. Compute each remaining stock's volatility as the standard deviation of its
   daily returns over months t-12 to t-1. Remove the most volatile 5% of stocks
   (the highest of twenty volatility groups).
3. The signal is the stock's compounded total return over months t-12 to t-7:
   the adjusted close at the end of month t-7 (six month-ends before the
   decision date) divided by the adjusted close at the end of month t-13 (twelve
   month-ends before the decision date), minus 1. Months t-6 to t-1 are not used
   in the signal.
4. Rank the remaining stocks on the signal and split them into ten groups of
   equal size. The winners are the top tenth and the losers are the bottom tenth.
5. Buy the winners with equal weights summing to +100% of NAV and short the
   losers with equal weights summing to -100% of NAV (gross exposure 200%, net
   zero).
6. Hold for one month, then rebuild both portfolios and reset the equal weights
   at the next month-end. Holding periods do not overlap.

Implementation notes
* A month-end is the last session of a calendar month in the price index. m[0] is
  the decision date and m[k] is the month-end k months earlier. (The engine's one
  forced initial decision is not a month-end; there the decision date still
  stands in for m[0].)
* The returns over months t-12 to t-1 are the daily returns after m[12] up to
  m[0]; those within month t-1 are the daily returns after m[1] up to m[0].
  Missing prices are not forward-filled.
* Volatility is the sample standard deviation. The floor(N / 20) most volatile
  stocks are removed, then each tenth holds floor(N_remaining / 10) stocks, so
  any remainder stays in the middle groups. Ties are broken by ticker.
* If fewer than 13 month-ends are available or a tenth would be empty, nothing
  is held.
* Each side is scaled by (1 - 1e-12) so that floating-point rounding cannot push
  gross exposure above the 200% limit.
* lookback = 290 sessions always contains the 13 month-ends needed.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12      # m[12]: start of the signal and volatility windows
SKIP_MONTHS = 6            # m[6]: end of the signal window
MIN_NONZERO_SHARE = 0.50
VOL_GROUPS = 20            # the highest of these volatility groups is removed
SIGNAL_GROUPS = 10
SIDE_GROSS = 1.0 - 1e-12   # +100% long and -100% short


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 290

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = np.asarray(prices.index.year) * 12 + np.asarray(prices.index.month)
        month_ends = np.flatnonzero(np.append(months[1:] != months[:-1], True))
        if len(month_ends) <= FORMATION_MONTHS:
            return {}

        now = int(month_ends[-1])
        previous = int(month_ends[-2])
        signal_end = int(month_ends[-1 - SKIP_MONTHS])
        start = int(month_ends[-1 - FORMATION_MONTHS])

        window = prices.iloc[start:]
        window = window.loc[:, window.notna().all()]
        returns = window.pct_change().iloc[1:]

        nonzero = returns != 0.0
        active = (nonzero.mean() >= MIN_NONZERO_SHARE) & (
            nonzero.iloc[-(now - previous):].mean() >= MIN_NONZERO_SHARE
        )
        eligible = sorted(window.columns[active.to_numpy()])

        volatility = returns[eligible].std().sort_values(ascending=False, kind="stable")
        remaining = sorted(volatility.index[len(volatility) // VOL_GROUPS:])

        size = len(remaining) // SIGNAL_GROUPS
        if size == 0:
            return {}

        signal = window[remaining].iloc[signal_end - start] / window[remaining].iloc[0] - 1.0
        ranked = signal.sort_values(ascending=False, kind="stable")

        weight = SIDE_GROSS / size
        targets = {ticker: float(weight) for ticker in ranked.index[:size]}
        targets.update({ticker: float(-weight) for ticker in ranked.index[-size:]})
        return targets

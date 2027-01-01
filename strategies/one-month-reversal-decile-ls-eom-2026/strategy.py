"""Prior-month total-return reversal, S&P 500 long-short.

Paper: Eom, C. (2026), "Cross-Sectional Momentum and Idiosyncratic Momentum:
Different Portfolios, Same Phenomenon", Korean Journal of Financial Studies
55(6), 559-634. doi:10.2139/ssrn.7766358

Rules (meta.json "rules"):
1. At the last session of each month, start from that day's S&P 500 members.
   Keep a stock only if it has prices for the whole 12-calendar-month formation
   window ending that day, its daily return is non-zero on at least 50% of the
   sessions in that window, and the same 50% condition holds within the month
   just ended.
2. Among the remaining stocks, compute the standard deviation of daily returns
   over the same 12 months and drop the 5% with the highest volatility.
3. Signal: each remaining stock's total return over the month just ended, its
   daily returns compounded (equal to this month-end adjusted close divided by
   the previous month-end adjusted close, minus 1). No day or month is skipped.
4. Sort on the signal into ten groups. Buy the lowest-return tenth (losers) and
   short the highest-return tenth (winners), equally weighted within each side:
   +100% of NAV spread over the losers and -100% over the winners. This is the
   reverse of the paper's winner-minus-loser portfolio, which loses money at
   this horizon.
5. Hold for one month and rebuild both sides from scratch at the next
   month-end; holding periods do not overlap.

Implementation notes
* Month-end closes are the last session of each calendar month. The formation
  window holds the daily returns of the 12 calendar months ending on the
  decision date, so its base is the month-end close 12 months earlier. A stock
  with any missing price from that base to the decision date is skipped.
* The engine's one forced initial decision is not a month-end: there the latest
  close stands in for the current month-end, and the "month just ended" is the
  current month to date.
* The volatility screen drops the floor(0.05 * n) most volatile stocks.
* Each side holds floor(n / 10) stocks. Ties are broken by ticker name.
* If fewer than 20 stocks pass both screens, all weights are zero.
* Weights are shrunk by a negligible factor so that floating-point rounding
  cannot push gross exposure above 2.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
MIN_NONZERO_SHARE = 0.5
VOL_DROP_DIVISOR = 20  # drop floor(n / 20), i.e. the most volatile 5%
GROUPS = 10
MIN_STOCKS = 20
SIDE_GROSS = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 270

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        months = prices.index.to_period("M")
        current = ctx.date.to_period("M")

        # Rows up to and including the month-end close 12 months earlier.
        rows_to_base = int((months <= current - FORMATION_MONTHS).sum())
        if rows_to_base == 0:
            return {}
        window = prices.iloc[rows_to_base - 1:]
        window = window.loc[:, window.notna().all()]
        window = window[sorted(window.columns)]

        returns = window.pct_change().iloc[1:]
        in_month = returns.index.to_period("M") == current
        nonzero = returns != 0.0
        traded = (nonzero.mean() >= MIN_NONZERO_SHARE) & (
            nonzero.loc[in_month].mean() >= MIN_NONZERO_SHARE
        )
        names = traded.index[traded.to_numpy(dtype=bool)]

        volatility = returns[names].std().sort_values(kind="stable")
        keep = len(volatility) - len(volatility) // VOL_DROP_DIVISOR
        names = sorted(volatility.index[:keep])
        if len(names) < MIN_STOCKS:
            return {}

        previous_month_end = window.loc[window.index.to_period("M") < current, names].iloc[-1]
        signal = window[names].iloc[-1] / previous_month_end - 1.0
        ranked = signal.sort_values(kind="stable")

        size = len(ranked) // GROUPS
        weight = SIDE_GROSS / size
        target = {ticker: float(weight) for ticker in ranked.index[:size]}
        target.update({ticker: float(-weight) for ticker in ranked.index[-size:]})
        return target

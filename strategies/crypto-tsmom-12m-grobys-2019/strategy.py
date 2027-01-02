"""Cryptocurrency 12-month time-series momentum (long or short each coin).

Paper: Grobys, K. and Sapkota, N. (2019), "Cryptocurrencies and momentum",
Economics Letters 180, 6-10. doi:10.1016/j.econlet.2019.03.028

Rules (meta.json "rules"):
1. The universe is BTC-USD, LTC-USD, XLM-USD, DOGE-USD, PPC-USD, NMC-USD,
   BCN-USD, FTC-USD, RDD-USD, XPM-USD and VTC-USD: coins named in the paper's
   list of large coins that existed before the end of 2014 and that free daily
   data cover (our choice of which of them to include).
2. On the last calendar day of each month, compute for each coin its cumulative
   return over the past 12 months: that day's close divided by the close on the
   last day of the month 12 months earlier, minus 1. No recent month is skipped.
   A coin without a price at either date is left out that month (our choice).
3. Each coin is judged on its own: take a long position if its 12-month return
   is positive, and a short position otherwise (a return of exactly zero counts
   as short).
4. Give every eligible coin the same absolute weight, 1/N, where N is the number
   of eligible coins, so gross exposure is 100% of NAV (our choice of equal
   weights and gross size). The net position can range from fully short to fully
   long. No volatility scaling, filter or stop is applied.
5. Hold the positions for one month and reset them at the next month-end from
   the new signals.

Implementation notes
* The close "on" a date is the last available close on or before it, at most
  MAX_STALE_DAYS calendar days old. A coin whose data has stopped for longer is
  not forward-filled and is left out.
* The engine's one forced initial decision may fall inside a month. There the
  latest close stands in for the current month-end close, and the base is still
  the last day of the month 12 months before the decision date's month.
* With no eligible coin the portfolio is all cash.
* lookback = 370 days: at most 367 rows from one month-end to the month-end 12
  months earlier (leap year), plus the allowance for a stale base close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_MONTHS = 12
MAX_STALE_DAYS = 3


def _closes_on(prices: pd.DataFrame, day: pd.Timestamp) -> pd.Series:
    """Each coin's last close in the few days up to ``day`` (NaN if none)."""
    recent = prices.loc[day - pd.Timedelta(days=MAX_STALE_DAYS):day]
    if recent.empty:
        return pd.Series(float("nan"), index=prices.columns)
    return recent.ffill().iloc[-1]


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD",
        "LTC-USD",
        "XLM-USD",
        "DOGE-USD",
        "PPC-USD",
        "NMC-USD",
        "BCN-USD",
        "FTC-USD",
        "RDD-USD",
        "XPM-USD",
        "VTC-USD",
    ]
    rebalance = "M"
    lookback = 370

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        base_day = (ctx.date.to_period("M") - MOMENTUM_MONTHS).end_time.normalize()
        now = _closes_on(prices, ctx.date)
        base = _closes_on(prices, base_day)

        signs: dict[str, float] = {}
        for coin in self.universe:
            # NaN compares False, so a missing price at either date drops the coin.
            if now[coin] > 0.0 and base[coin] > 0.0:
                signs[coin] = 1.0 if now[coin] / base[coin] - 1.0 > 0.0 else -1.0

        if not signs:
            return {}
        size = 1.0 / len(signs)
        return {coin: sign * size for coin, sign in signs.items()}

"""April and December effect in ADRs.

Paper: Lobão, J. (2019), "Seasonal anomalies in the market for American
depository receipts", Journal of Economics, Finance and Administrative Science
24(48), 241-265. doi:10.1108/jefas-09-2018-0088

The paper measures this monthly pattern but tests no trade on it: the trading
rule is ours.

Rules (meta.json "rules"):
1. Trade one fund, VEU, as the stand-in for the S&P ADR index, the ADR series in
   which the paper finds both months significant. When invested, the weight is
   100% of NAV, long.
2. Be invested for all of April's daily returns: buy at the close of the last
   NYSE session of March and sell at the close of the last session of April.
3. Be invested for all of December's daily returns: buy at the close of the last
   NYSE session of November and sell at the close of the last session of
   December.
4. In the other ten months hold cash (weight 0) and never go short (our choice).
   The strategy is therefore out of the market about five sixths of the time.
5. Timing (our choice): on each session t, work out from the NYSE holiday
   calendar the next session n1 and the session after it, n2. The target weight
   is 1 if n2 falls in April or December and 0 otherwise. Orders fill at the
   close of n1, so the position earns the return from n1 to n2. Send a new
   target only when it differs from the current position; otherwise return no
   change.

Implementation notes
* n1 and n2 come from date arithmetic only, never from price rows.
* The calendar skips weekends and the holidays that can affect whether n2 falls
  in April or December: New Year's Day (Jan 1, or Jan 2 when Jan 1 is a Sunday;
  no closure when it is a Saturday), Good Friday, Thanksgiving (fourth Thursday
  of November) and Christmas (observed on the nearest weekday). The other NYSE
  holidays and past one-off closures cannot change that answer.
* The current position is read from ctx.holdings. While it already matches the
  target the method returns None, so nothing is traded.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "VEU"
INVESTED_MONTHS = (4, 12)
WEIGHT = 1.0

MONDAY, THURSDAY, FRIDAY, SATURDAY, SUNDAY = 0, 3, 4, 5, 6
ONE_DAY = pd.Timedelta(days=1)


def _good_friday(year: int) -> pd.Timestamp:
    """Two days before Easter Sunday (Gregorian computus)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    el = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * el) // 451
    month, day = divmod(h + el - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1) - pd.Timedelta(days=2)


def _is_holiday(day: pd.Timestamp) -> bool:
    weekday = day.day_of_week
    if day.month == 1:
        return day.day == 1 or (day.day == 2 and weekday == MONDAY)
    if day.month in (3, 4):
        return day == _good_friday(day.year)
    if day.month == 11:
        return weekday == THURSDAY and 22 <= day.day <= 28
    if day.month == 12:
        return (
            day.day == 25
            or (day.day == 24 and weekday == FRIDAY)
            or (day.day == 26 and weekday == MONDAY)
        )
    return False


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    nxt = day + ONE_DAY
    while nxt.day_of_week in (SATURDAY, SUNDAY) or _is_holiday(nxt):
        nxt = nxt + ONE_DAY
    return nxt


class Strategy(BaseStrategy):
    universe = ["VEU"]
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        n1 = _next_session(ctx.date.normalize())
        n2 = _next_session(n1)
        invest = n2.month in INVESTED_MONTHS
        held = ctx.holdings.get(TICKER, 0.0) != 0.0
        if invest == held:
            return None
        return {TICKER: WEIGHT if invest else 0.0}

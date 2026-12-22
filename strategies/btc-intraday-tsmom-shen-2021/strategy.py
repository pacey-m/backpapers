"""Bitcoin intraday momentum: the opening window predicts the last half-hour.

Paper: Shen, D., Urquhart, A. and Wang, P. (2021), "Bitcoin intraday time
series momentum", Financial Review 57(2), 319-344. doi:10.1111/fire.12290

Rules (meta.json "rules"):
1. Day definition: a trading day ends at 17:00 New York time. Convert to UTC
   with daylight saving: 22:00 UTC in winter (EST), 21:00 UTC in summer (EDT).
2. Signal: r_ONFH = price at 09:40 New York time (the 30-minute mark after the
   Coinbase volume spike) divided by the price at the previous day's 17:00
   New York, minus 1. Use 5-minute or 1-minute bars.
3. Second signal: r_SLH = return of the half-hour 16:00 to 16:30 New York,
   from the close of the 16:00 bar to the close of the 16:30 bar.
4. Decision at 16:30 New York (UTC time shifted for daylight saving): if
   r_ONFH > 0 go long BTC-USD with weight +1.0; if r_ONFH <= 0 go short with
   weight -1.0. Optional combination filter (not used in the base rule): trade
   only when r_ONFH and r_SLH have opposite signs.
5. Exit: flatten to zero at 17:00 New York (the 'close-1' decision, filling
   one minute later). Hold nothing overnight, so the strategy is in the market
   about 30 minutes a day.
6. Weight magnitude is 1.0 NAV, so gross exposure is at most 1. Cash earns
   nothing.

Implementation notes
* Crypto decision times are fixed UTC clock times, so both candidate UTC times
  are listed: "20:30"/"21:30" (16:30 New York in EDT/EST) for entry and
  "20:59"/"21:59" (16:59 New York) for the exit. At each call ctx.time is
  converted to New York local time (pandas tz database, so daylight saving is
  exact); only the call whose local time is 16:30 enters and only the one at
  16:59 exits. The other calls return None.
* In the crypto calendar "close-1" means 23:59 UTC, not 17:00 New York, so
  rule 5's exit is implemented as the 16:59 New York decision, which fills one
  minute later at 17:00 New York, as the rule intends.
* Prices are 1-minute bar closes indexed by bar end time: the price "at 09:40"
  is the close of the bar ending 09:40 New York, and "at the previous day's
  17:00" the close of the bar ending 17:00 New York on the previous calendar
  day. If either bar is missing (or not positive), the day is skipped.
* r_SLH is only used by the optional filter, which the base rule does not use,
  so it is not computed.
* lookback = 1500 one-minute bars covers the 1410 minutes from the previous
  17:00 to 16:30 New York.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
NY_TZ = "America/New_York"
ENTRY_LOCAL = (16, 30)
EXIT_LOCAL = (16, 59)
SIGNAL_LOCAL = (9, 40)
DAY_END_LOCAL = (17, 0)
WEIGHT = 1.0


def _to_ny(ts: pd.Timestamp) -> pd.Timestamp:
    t = pd.Timestamp(ts)
    if t.tzinfo is None:
        t = t.tz_localize("UTC")
    return t.tz_convert(NY_TZ)


def _ny_to_utc_naive(day: pd.Timestamp, hour: int, minute: int) -> pd.Timestamp:
    local = pd.Timestamp(year=day.year, month=day.month, day=day.day,
                         hour=hour, minute=minute).tz_localize(NY_TZ)
    return local.tz_convert("UTC").tz_localize(None)


def _price_at(close: pd.Series, key: pd.Timestamp) -> float:
    pos = close.index.get_indexer([key])[0]
    if pos < 0:
        return float("nan")
    return float(close.iloc[pos])


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    lookback = 1500
    decision_times = ["20:30", "20:59", "21:30", "21:59"]
    bar = "1Min"
    fields = ["close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.time is None:
            return None
        local = _to_ny(ctx.time)
        hm = (local.hour, local.minute)

        if hm == EXIT_LOCAL:
            return {TICKER: 0.0} if ctx.holdings.get(TICKER, 0.0) != 0.0 else None
        if hm != ENTRY_LOCAL:
            return None

        idx = pd.DatetimeIndex(prices.index)
        if idx.tz is not None:
            idx = idx.tz_convert("UTC").tz_localize(None)
        close = pd.Series(prices[TICKER].to_numpy(dtype=float), index=idx)

        today = pd.Timestamp(local.date())
        yesterday = today - pd.Timedelta(days=1)
        p_open = _price_at(close, _ny_to_utc_naive(today, *SIGNAL_LOCAL))
        p_prev = _price_at(close, _ny_to_utc_naive(yesterday, *DAY_END_LOCAL))
        if not (math.isfinite(p_open) and math.isfinite(p_prev)) or p_prev <= 0.0 or p_open <= 0.0:
            return None

        r_onfh = p_open / p_prev - 1.0
        return {TICKER: WEIGHT if r_onfh > 0.0 else -WEIGHT}

"""Intraday momentum in major cryptocurrencies (12-hour signal).

Paper: Petukhina, A., Reule, R. C. G. and Härdle, W. K. (2020), "Rise of the
machines? Intraday high-frequency trading patterns of cryptocurrencies",
European Journal of Finance. doi:10.1080/1351847x.2020.1789684

Rules (meta.json "rules"):
1. Use 60-minute bars for BTC-USD, ETH-USD and LTC-USD, with decision times in UTC.
2. At 12:00 UTC, for each coin compute r = close at 12:00 UTC divided by the
   close at 00:01 UTC of the same day, minus 1.
3. If r > 0, target weight +1/3 for that coin. If r < 0, target weight -1/3.
   If r == 0, the weight is 0. Gross exposure is therefore at most 1.
4. At the 'close' decision time (24:00 UTC), set all weights to 0. Positions
   are held only from about 12:00 to 24:00 UTC.
5. The strategy is flat from 00:00 to 12:00 UTC. Orders fill one minute after
   each decision. No stops, no leverage.

Implementation notes
* Decision times are "12:00" and "close" (24:00 UTC). Bars are indexed by
  their END time, so at 12:00 the latest bar is the one ending at 12:00.
* With 60-minute bars there is no bar ending at 00:01. Following the
  extraction notes, the "00:01 close" is the close of the first available bar
  of the UTC day (normally the bar ending 01:00). The bar ending exactly at
  00:00 belongs to the previous day and is excluded.
* A coin is skipped (weight 0) for the day if it has no bar of the day, or if
  its bar ending at 12:00 is missing or NaN.
* At the "close" decision every weight is set to 0 (flat overnight).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

COIN_WEIGHT = 1.0 / 3.0


def _align(ts: pd.Timestamp, index: pd.DatetimeIndex) -> pd.Timestamp:
    """Put ``ts`` on the same timezone basis as ``index`` (UTC clock)."""
    if index.tz is None and ts.tzinfo is not None:
        return ts.tz_convert("UTC").tz_localize(None)
    if index.tz is not None and ts.tzinfo is None:
        return ts.tz_localize("UTC").tz_convert(index.tz)
    if index.tz is not None and ts.tzinfo is not None:
        return ts.tz_convert(index.tz)
    return ts


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "I"
    lookback = 30
    decision_times = ["12:00", "close"]
    bar = "60Min"
    fields = ["close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if ctx.is_close or ctx.time is None or len(prices) == 0:
            return flat

        idx = pd.DatetimeIndex(prices.index)
        now = _align(pd.Timestamp(ctx.time), idx)
        day_start = now.normalize()
        today = prices.loc[(idx > day_start) & (idx <= now)]

        out = dict(flat)
        for t in self.universe:
            if t not in today.columns:
                continue
            s = today[t].dropna()
            if len(s) == 0 or s.index[-1] != now:
                continue
            first = float(s.iloc[0])
            last = float(s.iloc[-1])
            if first <= 0.0:
                continue
            r = last / first - 1.0
            if r > 0.0:
                out[t] = COIN_WEIGHT
            elif r < 0.0:
                out[t] = -COIN_WEIGHT
        return out

"""Ethereum lead-lag signal for Bitcoin and Litecoin (hourly, high-liquidity).

Paper: Amor, L., Galil, K. and Shapir, O. M. (2026), "Challenging Bitcoin's
dominance: Ethereum's evolving market influence post-Berlin upgrade",
Finance Research Letters. doi:10.1016/j.frl.2026.111114

Rules (meta.json "rules"):
1. Use 60-minute bars from the intraday crypto data (UTC calendar). Decision
   times are the top of every hour: 01:00, 02:00, ..., 23:00 UTC, plus "close"
   (24:00 UTC). Orders fill one minute later, as the engine specifies.
2. At each decision time, take the 60-minute bar that just completed. Compute
   ETH's hourly return r_ETH = close of that bar / close of the previous
   60-minute bar - 1.
3. Liquidity state: the dollar volume of the just-completed ETH bar is its
   volume times its close. Compare it with the median dollar volume of the
   previous 720 completed 60-minute ETH bars (about 30 days), excluding the
   current bar. The hour counts as high liquidity if the current bar's dollar
   volume is strictly above that median.
4. If the hour is high liquidity and r_ETH > 0, the target weights are
   BTC-USD +0.5 and LTC-USD +0.5.
5. If the hour is high liquidity and r_ETH < 0, the target weights are
   BTC-USD -0.5 and LTC-USD -0.5.
6. If the hour is not high liquidity, or r_ETH is exactly 0, or there are fewer
   than 720 prior bars, the target weights are 0 for both coins (all cash).
7. ETH-USD is a signal only, and its weight is always 0. Gross exposure is at
   most 1. Each decision overwrites the previous one, so a position whose
   target is unchanged is not traded.

Implementation notes
* lookback = 721 bars: the just-completed bar plus the 720 before it (the
  previous bar for r_ETH is the newest of those 720).
* Fewer than 720 priced prior ETH bars (missing close or volume) -> all cash.
* Missing bars: if the latest bar does not end at the decision time (within
  one bar), or the previous bar is not exactly 60 minutes earlier, the
  "just-completed bar" or its predecessor is missing, so the target is all
  cash. The UTC "close" decision (24:00) sees the 23:00-24:00 bar.
* "Unchanged target is not traded": when a coin is already held on the same
  side as its new target, its weight is returned as None (keep), so drifted
  positions are not re-trimmed back to 0.5 every hour. Zeros are always sent
  explicitly so positions close when the signal turns off.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "ETH-USD"
TRADED = ["BTC-USD", "LTC-USD"]
LEG_WEIGHT = 0.5
MEDIAN_BARS = 720
BAR = pd.Timedelta(minutes=60)


def _align(ts: pd.Timestamp, ref: pd.Timestamp) -> pd.Timestamp:
    """Put ts on the same tz-awareness as ref (both in UTC)."""
    if ref.tz is None and ts.tz is not None:
        return ts.tz_convert("UTC").tz_localize(None)
    if ref.tz is not None and ts.tz is None:
        return ts.tz_localize("UTC").tz_convert(ref.tz)
    return ts


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "I"
    decision_times = [f"{h:02d}:00" for h in range(1, 24)] + ["close"]
    bar = "60Min"
    fields = ["close", "volume"]
    lookback = MEDIAN_BARS + 1

    def _flat(self) -> dict[str, float | None]:
        return {SIGNAL: 0.0, **{t: 0.0 for t in TRADED}}

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        if len(prices) < MEDIAN_BARS + 1:
            return self._flat()

        close = prices["close"][SIGNAL]
        volume = prices["volume"][SIGNAL]
        idx = prices.index
        last_end, prev_end = idx[-1], idx[-2]

        # The just-completed bar and its predecessor must both exist.
        if prev_end != last_end - BAR:
            return self._flat()
        if ctx.time is not None:
            now = _align(pd.Timestamp(ctx.time), last_end)
            if abs(now - last_end) >= BAR:
                return self._flat()

        c_now, c_prev = float(close.iloc[-1]), float(close.iloc[-2])
        v_now = float(volume.iloc[-1])
        if not all(math.isfinite(x) for x in (c_now, c_prev, v_now)) or c_prev <= 0.0:
            return self._flat()

        r_eth = c_now / c_prev - 1.0
        dollar_vol_now = v_now * c_now
        prior = (volume.iloc[-MEDIAN_BARS - 1:-1] * close.iloc[-MEDIAN_BARS - 1:-1]).dropna()
        if len(prior) < MEDIAN_BARS:
            return self._flat()
        high_liquidity = dollar_vol_now > float(prior.median())

        if not high_liquidity or r_eth == 0.0:
            return self._flat()

        target = LEG_WEIGHT if r_eth > 0.0 else -LEG_WEIGHT
        out: dict[str, float | None] = {SIGNAL: 0.0}
        for t in TRADED:
            held = float(ctx.holdings.get(t, 0.0))
            out[t] = None if held * target > 0.0 else target
        return out

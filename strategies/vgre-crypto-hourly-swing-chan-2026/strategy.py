"""Volume-confirmed golden-ratio swing overlay on Bitcoin and Ether (hourly).

Paper: Chan, L. C. W. J. and Wong, W.-K. (2026), "Volume-Weighted Golden Ratio
Estimator (vGRE) for Drawdown and Tail-Risk Control in Wealth Management
Portfolios", Advances in Decision Sciences. doi:10.47654/ijwm-v2y2026p1-23

Rules (meta.json "rules"):
1. Instruments: BTC-USD and ETH-USD. Each has its own slice of 50% of NAV and
   its own state, either long or in cash. Both start in cash.
2. Decide every hour around the clock on 60-minute bars: at 01:00, 02:00, ...,
   23:00 UTC and at the daily close (24:00 UTC). Orders fill one minute after
   the decision, as the engine does.
3. For each coin, let the signal bar be the most recently completed 60-minute
   bar at the decision time. The swing window is the 89 bars immediately before
   the signal bar (the signal bar is excluded), taken across day boundaries
   including weekends.
4. In the swing window, H is the highest bar high, L is the lowest bar low and
   R = H - L. The upper golden level is L + 0.618 * R and the lower golden level
   is L + 0.382 * R.
5. Volume confirmation: the signal bar is confirmed if its volume is strictly
   greater than the simple average volume of the 21 bars immediately before it.
6. Entry: if the coin is in cash, the signal bar's close is strictly above the
   upper golden level and the bar is volume-confirmed, set the coin to long.
7. Exit: if the coin is long, the signal bar's close is strictly below the lower
   golden level and the bar is volume-confirmed, set the coin to cash.
8. In every other case the coin keeps its current state. If R = 0, or fewer than
   89 earlier bars are available, the coin keeps its current state.
9. Target weights: 0.5 for each coin that is long and 0 for each coin in cash,
   with no short positions and no leverage. Orders are sent only at decision
   times where at least one coin changes state (both coins are then set to their
   target weights); otherwise the function returns no change.
10. Unused capital stays in cash and earns nothing. Each coin is expected to be
    in cash for a substantial part of the time, roughly 40-60%.

Implementation notes
* A coin's state is read from the current position: a weight above 0 means long.
* Bars are counted per coin as available bars, not clock hours: rows with a
  missing high, low, close or volume for that coin are dropped.
* A coin with no new bar at a decision time keeps its state. No explicit check
  is needed: re-evaluating the same signal bar and window cannot flip the state
  that bar has already produced.
* lookback = 200 bars leaves a margin over the 90 needed when bars are missing.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SWING_BARS = 89
VOLUME_BARS = 21
UPPER_LEVEL = 0.618
LOWER_LEVEL = 0.382
SLICE = 0.5
LOOKBACK = 200
DECISION_TIMES = [f"{hour:02d}:00" for hour in range(1, 24)] + ["close"]


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "I"
    decision_times = DECISION_TIMES
    bar = "60Min"
    fields = ["high", "low", "close", "volume"]
    lookback = LOOKBACK

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        current = {t: ctx.holdings.get(t, 0.0) > 0.0 for t in self.universe}
        target = {t: self._next_state(prices, t, current[t]) for t in self.universe}
        if target == current:
            return None
        return {t: (SLICE if target[t] else 0.0) for t in self.universe}

    def _next_state(self, prices: pd.DataFrame, ticker: str, is_long: bool) -> bool:
        """True if ``ticker`` should be long after the latest completed bar."""
        bars = pd.DataFrame({name: prices[name][ticker] for name in self.fields}).dropna()
        if len(bars) < SWING_BARS + 1:
            return is_long

        signal = bars.iloc[-1]
        swing = bars.iloc[-(SWING_BARS + 1):-1]
        low = float(swing["low"].min())
        span = float(swing["high"].max()) - low
        if span <= 0.0:
            return is_long

        average_volume = float(swing["volume"].iloc[-VOLUME_BARS:].mean())
        if not float(signal["volume"]) > average_volume:
            return is_long

        close = float(signal["close"])
        if not is_long and close > low + UPPER_LEVEL * span:
            return True
        if is_long and close < low + LOWER_LEVEL * span:
            return False
        return is_long

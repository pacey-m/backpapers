"""Bitcoin hourly Bollinger breakout with an EMA 50/200 trend filter.

Paper: Atchula, V. M. R. and Pareek, P. K. (2026), "Evaluating Technical Trend
Filters for a Bollinger Band Breakout-and-Reversal Strategy Across Multiple
Timeframes", Research Square (preprint). doi:10.21203/rs.3.rs-11526322/v1

Rules (meta.json "rules"):
1. Data: BTC-USD 60-minute bars on the UTC crypto calendar. Decisions are taken
   at the close of every hourly bar: decision times "01:00", "02:00", ...,
   "23:00" and "close" (24:00 UTC). Each order fills one minute later.
2. At each decision, use the series of completed hourly closes up to and
   including the current bar.
3. Bollinger Bands: basis = simple mean of the last 20 hourly closes;
   sd = population standard deviation (divide by N) of the same 20 closes;
   upper = basis + 2*sd; lower = basis - 2*sd.
4. Trend filter: EMA50 and EMA200 are exponential moving averages of hourly
   closes with smoothing factor alpha = 2/(N+1), recursive form, computed over
   all hourly history available in the window.
5. Long signal: the current hourly close is strictly above the upper band and
   EMA50 > EMA200.
6. Short signal: the current hourly close is strictly below the lower band and
   EMA50 < EMA200.
7. If a long signal occurs and the strategy is not already long, set the
   BTC-USD weight to +1.0 (100% of NAV long); this also closes any short.
8. If a short signal occurs and the strategy is not already short, set the
   weight to -1.0 (100% of NAV short); this also closes any long.
9. In every other case, including a raw band breakout that the filter blocks,
   return no change. The position is held until an opposite signal reverses
   it. There is no stop-loss, profit target or time exit.
10. Before the first signal the strategy is flat (all cash). No decision is
    taken until at least 200 hourly closes are available.

Implementation notes
* bar = "60Min"; prices.index holds bar END times, so at decision "HH:00" the
  last row is the bar that just closed (the "current bar").
* EMAs use pandas ewm(span=N, adjust=False) over every close in the window
  (lookback = 700 bars, about 29 days), seeded at the first close; this
  approximates Pine's EMA seeding.
* The current position is read from ctx.holdings (sign of the BTC-USD weight).
* With fewer than 200 valid hourly closes, the strategy returns None.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
BB_WINDOW = 20
BB_K = 2.0
EMA_FAST = 50
EMA_SLOW = 200
MIN_CLOSES = 200
POSITION = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    decision_times = [f"{h:02d}:00" for h in range(1, 24)] + ["close"]
    bar = "60Min"
    fields = ["close"]
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        closes = prices[TICKER].dropna()
        if len(closes) < MIN_CLOSES:
            return None

        last = float(closes.iloc[-1])
        window = closes.iloc[-BB_WINDOW:]
        basis = float(window.mean())
        sd = float(window.std(ddof=0))
        upper = basis + BB_K * sd
        lower = basis - BB_K * sd

        ema_fast = float(closes.ewm(span=EMA_FAST, adjust=False).mean().iloc[-1])
        ema_slow = float(closes.ewm(span=EMA_SLOW, adjust=False).mean().iloc[-1])

        held = float(ctx.holdings.get(TICKER, 0.0))

        if last > upper and ema_fast > ema_slow and held <= 0.0:
            return {TICKER: POSITION}
        if last < lower and ema_fast < ema_slow and held >= 0.0:
            return {TICKER: -POSITION}
        return None

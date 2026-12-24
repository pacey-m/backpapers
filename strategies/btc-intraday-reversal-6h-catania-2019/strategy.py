"""Bitcoin 6-hour reversal (negative intraday autocorrelation).

Paper: Catania, L. and Sandholdt, M. (2019), "Bitcoin at High Frequency",
Journal of Risk and Financial Management 12(1), 36. doi:10.3390/jrfm12010036

Rules (meta.json "rules"):
1. Instrument: BTC-USD only, using Coinbase 1-minute bars aggregated to
   60-minute bars. Decision times are in UTC.
2. Decision times are 06:00, 12:00, 18:00 and 'close' (24:00 UTC), i.e. four
   decisions per day on a six-hour grid.
3. At each decision time, compute the return over the previous six hours: the
   last available price at the decision time divided by the price at the
   previous decision time, minus 1.
4. If that return is below 0, target weight +1.0 (long BTC-USD). If it is above
   0, target weight -1.0 (short BTC-USD). If it is exactly 0, keep the current
   position.
5. The position is held until the next decision time and then recomputed, so
   the strategy is always fully long or fully short after the first decision.
   Gross exposure is 1.0, with no leverage.
6. There is no stop-loss, filter or volatility scaling.
7. Orders fill one minute after the decision, as the engine does by default.

Implementation notes
* The price at a decision is the close of the 60-minute bar ending at that
  decision time (the last row of ``prices``). The price at the previous
  decision is the close of the bar ending exactly six hours earlier, looked up
  by timestamp. The 'close' decision therefore compares 24:00 with 18:00.
* If that earlier bar is not in the window (the first decision, or a gap in the
  data), there is no previous decision price: nothing is traded (``None``), so
  the strategy starts flat and otherwise keeps its position.
* If the signal has the same sign as the current position, ``None`` is
  returned: the position is kept (drifting with price) and no trade is made,
  so only sign changes generate turnover.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
HORIZON = pd.Timedelta(hours=6)
WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    decision_times = ["06:00", "12:00", "18:00", "close"]
    bar = "60Min"
    fields = ["close"]
    lookback = 24

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        series = prices[TICKER].dropna()
        if len(series) < 2:
            return None
        last_time = series.index[-1]
        prev_time = last_time - HORIZON
        if prev_time not in series.index:
            return None
        last = float(series.iloc[-1])
        prev = float(series.loc[prev_time])
        if not (prev > 0.0) or not (last > 0.0):
            return None

        ret = last / prev - 1.0
        if ret < 0.0:
            target = WEIGHT
        elif ret > 0.0:
            target = -WEIGHT
        else:
            return None

        held = float(ctx.holdings.get(TICKER, 0.0))
        if held * target > 0.0:
            return None
        return {TICKER: target}

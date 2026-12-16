"""Triple EMA trend following (hourly, SPY proxy).

Paper: Borole, D. (2026), "A Triple EMA Trend Following Strategy on the
NIFTY 50 Index", SSRN working paper. doi:10.2139/ssrn.7781382

Rules (meta.json "rules"):
1. Use 60-minute SPY bars (regular hours). Decision times are the closes of the
   hourly bars: 10:30, 11:30, 12:30, 13:30, 14:30 and 15:30 US Eastern, using
   only completed bars. Orders fill one minute later.
2. Compute on the 60-minute bar series (continuous across days):
   DEMA = 2*EMA(close,9) - EMA(EMA(close,9),9); OPENEMA = EMA(open,21);
   TREND = EMA(close,5).
3. Long signal: DEMA crosses above OPENEMA on the latest bar (DEMA > OPENEMA
   now and DEMA <= OPENEMA on the previous bar) and the bar close is above TREND.
4. Short signal: DEMA crosses below OPENEMA on the latest bar and the bar close
   is below TREND.
5. On a long signal, target weight +1.0; on a short signal, target weight -1.0.
   A signal opposite to the current position reverses it. Without a signal,
   keep the current position (return no change).
6. Take profit: if a position's gain relative to its entry price reaches 2% at
   a decision time, close it to 0 and stay flat until the next signal. There is
   no stop loss.
7. The position is held overnight. Size is 100% of NAV, so profits compound.
   The strategy is flat only before the first signal and after take-profits;
   it is otherwise always long or short.

Implementation notes
* Bars are the engine's 60-minute bars anchored at the 09:30 open and indexed by
  end time (10:30, ..., 15:30, plus a 16:00 half-hour bar that closes the day).
  The series is used continuously across days. At each decision the latest
  completed bar is the one ending at the decision time.
* EMAs are recursive (pandas ewm with span=N, adjust=False), warmed up on the
  lookback window of 300 bars (about 40 sessions). That is far longer than the
  longest EMA, so the warm-up has negligible effect.
* "Crosses below" is the mirror of rule 3: DEMA < OPENEMA now and
  DEMA >= OPENEMA on the previous bar.
* A signal needs both the latest and the previous bar's DEMA/OPENEMA values. If
  either is unavailable (NaN), there is no signal.
* Precedence at a decision (ambiguous in the rules; simplest reading):
  (a) a signal opposite to the held position reverses it;
  (b) otherwise, if a position is held and its gain reaches 2%, it is closed;
  (c) otherwise, when flat, a signal opens a position;
  (d) otherwise nothing changes (return None). A signal in the direction of
  the position already held keeps that position unchanged.
* The gain is measured as the latest bar close against ctx.entry_price (the
  entry fill price), signed by the position's direction. The take-profit is
  checked only at the hourly decision times, not on every minute.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "SPY"
DEMA_SPAN = 9
OPEN_EMA_SPAN = 21
TREND_SPAN = 5
TAKE_PROFIT = 0.02
SIZE = 1.0


def _ema(series: pd.Series, span: int) -> pd.Series:
    return series.ewm(span=span, adjust=False).mean()


class Strategy(BaseStrategy):
    universe = ["SPY"]
    rebalance = "I"
    decision_times = ["10:30", "11:30", "12:30", "13:30", "14:30", "15:30"]
    bar = "60Min"
    fields = ["open", "close"]
    lookback = 300

    def _signal(self, prices: pd.DataFrame) -> int:
        close = prices["close"][TICKER].dropna()
        opens = prices["open"][TICKER].dropna()
        if len(close) < 2 or len(opens) < 2:
            return 0
        ema_c = _ema(close, DEMA_SPAN)
        dema = 2.0 * ema_c - _ema(ema_c, DEMA_SPAN)
        open_ema = _ema(opens, OPEN_EMA_SPAN).reindex(dema.index)
        trend = _ema(close, TREND_SPAN)

        d_now, d_prev = float(dema.iloc[-1]), float(dema.iloc[-2])
        o_now, o_prev = float(open_ema.iloc[-1]), float(open_ema.iloc[-2])
        c_now, t_now = float(close.iloc[-1]), float(trend.iloc[-1])
        values = (d_now, d_prev, o_now, o_prev, c_now, t_now)
        if not all(math.isfinite(v) for v in values):
            return 0
        if d_now > o_now and d_prev <= o_prev and c_now > t_now:
            return 1
        if d_now < o_now and d_prev >= o_prev and c_now < t_now:
            return -1
        return 0

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        signal = self._signal(prices)
        held = float(ctx.holdings.get(TICKER, 0.0))
        position = 1 if held > 0 else (-1 if held < 0 else 0)

        # (a) Opposite signal reverses the position.
        if position != 0 and signal == -position:
            return {TICKER: float(signal) * SIZE}

        # (b) Take profit on the held position.
        if position != 0:
            entry = ctx.entry_price.get(TICKER)
            last = float(prices["close"][TICKER].iloc[-1])
            if entry is not None and entry > 0 and math.isfinite(last):
                gain = position * (last / float(entry) - 1.0)
                if gain >= TAKE_PROFIT:
                    return {TICKER: 0.0}
            return None

        # (c) Flat: enter on a signal.
        if signal != 0:
            return {TICKER: float(signal) * SIZE}

        # (d) No change.
        return None

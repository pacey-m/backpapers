"""VPVMA: a volume- and volatility-weighted MACD on S&P 500 stocks.

Paper: Chio, P. T. (2022), "A comparative study of the MACD-base trading
strategies: evidence from the US stock market". arXiv:2206.12282

Rules (meta.json "rules"):
1. Each NYSE session, for every current S&P 500 member, compute the signal from
   daily bars up to and including that day. Trades execute at the next session's
   close.
2. Typical price of each day: TP = (high + low + close) / 3.
3. SVWMA = sum(TP x volume) / sum(volume) over the last 12 sessions; LVWMA is the
   same over the last 26 sessions, both including the current day.
4. Daily volatility DV: the standard deviation of that single day's open, high,
   low and close (population form).
5. VPVMA = EMA12(SVWMA x DV) - EMA26(LVWMA x DV), EMA smoothing factor 2/(n+1),
   recursive and started at the first valid value. (The paper's printed long leg
   repeats SVWMA; it is read as LVWMA.)
6. Signal line VPVMAS = simple average of the last 9 daily VPVMA values.
7. Buy on day t: VPVMA(t) > 1.1 x VPVMAS(t) and VPVMA(t-1) <= VPVMAS(t-1).
8. Sell on day t: VPVMA(t) < 0.8 x VPVMAS(t) and VPVMA(t-1) <= VPVMAS(t-1).
9. Each stock is flat or long, followed day by day from the start of its data,
   beginning flat. When flat only the buy condition is tested; when long only the
   sell condition. Otherwise the state is unchanged. Long only.
10. With N the number of current members that have a price on the day, each long
    stock gets 1/N and each flat stock 0. The rest stays in cash.

Implementation notes
* A day with a missing or non-positive open, high, low, close or volume is
  missing. Both volume-weighted averages need a full window of valid days, and
  the signal line needs 9 valid VPVMA values. The EMAs skip missing days.
* A comparison with a missing value is False, so it leaves the state unchanged.
* Warm-up (from the extraction notes, not in the rules): no signal is acted on
  until the stock has 60 valid sessions, so the EMAs and signal line can settle.
* The state depends on the whole path, so ``expanding = True`` and it is rebuilt
  from the first row on every call (the history begins in 2016).
* The full weight vector is returned every day, so long positions are
  rebalanced to 1/N daily.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_WINDOW = 12
LONG_WINDOW = 26
SIGNAL_WINDOW = 9
BAND = 0.1
BUY_MULTIPLE = 1.0 + BAND
SELL_MULTIPLE = 1.0 - 2.0 * BAND
MIN_VALID_SESSIONS = 60


def _weighted_leg(tp_volume: pd.DataFrame, volume: pd.DataFrame, dv: np.ndarray, window: int) -> pd.DataFrame:
    """EMA(window) of (volume-weighted average of TP over ``window`` days x DV)."""
    vwma = tp_volume.rolling(window).sum() / volume.rolling(window).sum()
    return (vwma * dv).ewm(span=window, adjust=False, ignore_na=True).mean()


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = MIN_VALID_SESSIONS
    expanding = True
    fields = ["open", "high", "low", "volume"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        close = prices.to_numpy(dtype=float)
        open_ = ctx.bars["open"].to_numpy(dtype=float)
        high = ctx.bars["high"].to_numpy(dtype=float)
        low = ctx.bars["low"].to_numpy(dtype=float)
        volume = ctx.bars["volume"].to_numpy(dtype=float)

        n_priced = int(np.isfinite(close[-1]).sum())
        if n_priced == 0:
            return {}

        valid = (open_ > 0.0) & (high > 0.0) & (low > 0.0) & (close > 0.0) & (volume > 0.0)
        typical = (high + low + close) / 3.0
        mean = (open_ + high + low + close) / 4.0
        dv = np.sqrt(
            ((open_ - mean) ** 2 + (high - mean) ** 2 + (low - mean) ** 2 + (close - mean) ** 2) / 4.0
        )
        dv = np.where(valid, dv, np.nan)
        tp_volume = pd.DataFrame(np.where(valid, typical * volume, np.nan))
        valid_volume = pd.DataFrame(np.where(valid, volume, np.nan))

        short_leg = _weighted_leg(tp_volume, valid_volume, dv, SHORT_WINDOW)
        long_leg = _weighted_leg(tp_volume, valid_volume, dv, LONG_WINDOW)
        # The EMAs carry their last value over missing days: blank those days again.
        vpvma = (short_leg - long_leg).where(valid)
        signal = vpvma.rolling(SIGNAL_WINDOW).mean()

        line = vpvma.to_numpy(dtype=float)
        average = signal.to_numpy(dtype=float)
        was_below = np.zeros(line.shape, dtype=bool)
        was_below[1:] = line[:-1] <= average[:-1]
        settled = np.cumsum(valid, axis=0) >= MIN_VALID_SESSIONS
        buy = (line > BUY_MULTIPLE * average) & was_below & settled
        sell = (line < SELL_MULTIPLE * average) & was_below & settled

        is_long = np.zeros(line.shape[1], dtype=bool)
        for buy_today, sell_today in zip(buy, sell):
            is_long = np.where(is_long, ~sell_today, buy_today)

        slice_weight = 1.0 / n_priced
        held = is_long & np.isfinite(close[-1])
        return {ticker: (slice_weight if long_ else 0.0) for ticker, long_ in zip(prices.columns, held.tolist())}

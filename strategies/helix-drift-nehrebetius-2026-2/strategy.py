"""Helix Drift: range-filtered mean reversion in major currency pairs.

Paper: Dom Inwestycyjny Nehrebetius S.A. (2026), "RiskAnalysisVector: a
trade-filtering layer for rule-based crypto and FX strategies — a 12-month
own-account study", Zenodo. doi:10.5281/zenodo.24573856

Rules (meta.json "rules"):
1. Trade three pairs independently, deciding at every daily close: EUR/USD
   through 6E=F, GBP/USD through 6B=F and USD/JPY through 6J=F. For USD/JPY,
   compute everything on the inverted yen future (close = 1/close,
   high = 1/low, low = 1/high); being long USD/JPY means a negative weight in
   6J=F, and being short USD/JPY a positive one.
2. For each pair, take the mean and the standard deviation of the last 20 daily
   closes, including today's (sample standard deviation, our choice), and set
   z = (today's close - mean) / standard deviation.
3. For each pair, compute ATR(14) and ADX(14) from daily high, low and close
   with Wilder's smoothing (our choice).
4. Entry, only when the pair has no open position: if ADX(14) is below 20 and z
   is above +2, sell the pair short; if ADX(14) is below 20 and z is below -2,
   buy the pair. Otherwise open nothing. The trade fills at the next session's
   close.
5. Size each trade for the same fixed risk in every pair: notional as a
   fraction of NAV = 0.0025 / (2 x ATR(14) / close) on the signal day, capped
   at one third of NAV (the 0.25% risk and the cap are our choice), so total
   exposure never exceeds 100% of NAV (the strategy uses no leverage). The size
   is set at entry and not adjusted afterwards; unused capital stays in cash.
6. Stop: the stop distance is 2 x ATR(14) / close as measured on the signal
   day. At each daily close (our choice: closes only), exit if the pair has
   moved against the position by that fraction or more from the fill price.
7. Time exit: hold for at most 7 sessions after the entry fill. If the stop has
   not been hit, order the exit at the close of the sixth session after the
   fill, so that it fills at the close of the seventh.
8. The ADX filter blocks new entries only and never closes an open position.
   There is no exit on a return to the average and no adding to an open
   position. A pair whose exit is ordered today can signal a new entry from the
   next session (our choice).

Implementation notes
* The stop is a close-based stop: it is checked on daily closes only.
* ATR and ADX use all history up to the decision date (expanding = True). Each
  Wilder average is seeded with the plain mean of its first 14 values. Bars with
  a missing high, low or close are skipped, and the latest complete bar's values
  stand in. DX is 0 when its denominator is 0.
* The signal day of an open position is the session before its entry (fill)
  date, so the stop distance is recomputed there and no state is kept.
* Open positions that do not exit are returned as None, so they keep the size
  set at entry. An exit order leaves the pair held until the next close, when it
  is flat and may signal again.
* No new trade is opened if today's close is missing, or if the standard
  deviation or ATR is zero or unknown.
* Only scale-free quantities are used (z, ADX, ATR/close, price ratios), as the
  futures prices are back-adjusted.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

INVERTED = ("6J=F",)  # USD/JPY is the inverse of the yen future
Z_WINDOW = 20
Z_ENTRY = 2.0
PERIOD = 14
ADX_MAX = 20.0
RISK = 0.0025
STOP_ATRS = 2.0
MAX_SIZE = 1.0 / 3.0
EXIT_AFTER = 6  # sessions after the fill at which the time exit is ordered


def _wilder(values: np.ndarray) -> np.ndarray:
    """Wilder average, seeded with the mean of the first PERIOD values."""
    seeded = np.concatenate(([values[:PERIOD].mean()], values[PERIOD:]))
    return pd.Series(seeded).ewm(alpha=1.0 / PERIOD, adjust=False).mean().to_numpy()


def _atr_adx(prices: pd.DataFrame, ctx: Context, ticker: str) -> tuple[pd.Series, float]:
    """ATR(14)/close for every complete bar, and the latest ADX(14), of the pair."""
    bars = pd.DataFrame(
        {"high": ctx.bars["high"][ticker], "low": ctx.bars["low"][ticker], "close": prices[ticker]}
    ).dropna()
    if len(bars) <= PERIOD:
        return pd.Series(dtype=float), float("nan")
    high = bars["high"].to_numpy(dtype=float)
    low = bars["low"].to_numpy(dtype=float)
    close = bars["close"].to_numpy(dtype=float)
    if ticker in INVERTED:
        high, low, close = 1.0 / low, 1.0 / high, 1.0 / close

    prev_close = close[:-1]
    true_range = np.maximum(
        high[1:] - low[1:],
        np.maximum(np.abs(high[1:] - prev_close), np.abs(low[1:] - prev_close)),
    )
    up = high[1:] - high[:-1]
    down = low[:-1] - low[1:]
    plus_dm = np.where((up > down) & (up > 0.0), up, 0.0)
    minus_dm = np.where((down > up) & (down > 0.0), down, 0.0)

    atr = _wilder(true_range)
    atr_ratio = pd.Series(atr / close[PERIOD:], index=bars.index[PERIOD:])

    plus_di = np.divide(_wilder(plus_dm), atr, out=np.zeros_like(atr), where=atr > 0.0)
    minus_di = np.divide(_wilder(minus_dm), atr, out=np.zeros_like(atr), where=atr > 0.0)
    total = plus_di + minus_di
    dx = np.divide(100.0 * np.abs(plus_di - minus_di), total, out=np.zeros_like(total), where=total > 0.0)
    adx = float(_wilder(dx)[-1]) if len(dx) >= PERIOD else float("nan")
    return atr_ratio, adx


def _exit_due(prices: pd.DataFrame, ctx: Context, ticker: str, direction: float) -> bool:
    """True if the time exit or the close-based stop fires for an open position."""
    if ctx.sessions_held(ticker, prices) >= EXIT_AFTER:
        return True
    earlier = prices.index[prices.index < ctx.entry_date[ticker]]
    if len(earlier) == 0:
        return False
    atr_ratio, _ = _atr_adx(prices, ctx, ticker)
    at_signal = atr_ratio.loc[:earlier[-1]]
    if len(at_signal) == 0:
        return False
    move = float(prices[ticker].iloc[-1]) / float(ctx.entry_price[ticker]) - 1.0
    if ticker in INVERTED:
        move = float(ctx.entry_price[ticker]) / float(prices[ticker].iloc[-1]) - 1.0
    return bool(direction * move <= -STOP_ATRS * float(at_signal.iloc[-1]))


def _entry_weight(prices: pd.DataFrame, ctx: Context, ticker: str) -> float | None:
    """Futures weight of a new trade, or None if there is no entry signal."""
    if not np.isfinite(prices[ticker].iloc[-1]):
        return None
    close = prices[ticker].dropna()
    if len(close) < Z_WINDOW:
        return None
    window = close.iloc[-Z_WINDOW:].to_numpy(dtype=float)
    if ticker in INVERTED:
        window = 1.0 / window
    std = float(window.std(ddof=1))
    if not std > 0.0:
        return None
    z = float(window[-1] - window.mean()) / std
    if not abs(z) > Z_ENTRY:
        return None

    atr_ratio, adx = _atr_adx(prices, ctx, ticker)
    if not adx < ADX_MAX or len(atr_ratio) == 0:
        return None
    stop = STOP_ATRS * float(atr_ratio.iloc[-1])
    if not stop > 0.0:
        return None

    size = min(RISK / stop, MAX_SIZE)
    direction = -1.0 if z > 0.0 else 1.0  # fade the move in the pair
    orientation = -1.0 if ticker in INVERTED else 1.0
    return float(direction * orientation * size)


class Strategy(BaseStrategy):
    universe = ["6E=F", "6B=F", "6J=F"]
    rebalance = "D"
    lookback = 100
    expanding = True
    fields = ["high", "low"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        orders: dict[str, float | None] = {ticker: None for ticker in self.universe}
        for ticker in self.universe:
            held = ctx.holdings.get(ticker, 0.0)
            if held != 0.0:
                orientation = -1.0 if ticker in INVERTED else 1.0
                direction = orientation * (1.0 if held > 0.0 else -1.0)
                if _exit_due(prices, ctx, ticker, direction):
                    orders[ticker] = 0.0
            else:
                orders[ticker] = _entry_weight(prices, ctx, ticker)
        if all(weight is None for weight in orders.values()):
            return None
        return orders

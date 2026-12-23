"""Filtered 5-minute opening-range breakout ("four judges") on sector ETFs.

Paper: Riyansh (2026), "Does the Opening-Range Breakout Survive an Honest
Backtest? Evidence from the S&P 500", Zenodo working paper.
doi:10.5281/zenodo.23912605

Rules (meta.json "rules"):
1. Instruments: the ten sector ETFs XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV,
   XLY, XLRE are tradable. SPY is a signal only and always has weight 0. Use
   5-minute bars.
2. Single decision time each day: 09:35 ET, right after the 09:30-09:35 bar
   closes. Orders fill one minute later. A second decision time at 'close-1'
   flattens everything; no position is held overnight.
3. Judge 1 (market regime), evaluated on the previous session's data: SPY's
   previous daily close must be above its 200-session simple moving average of
   daily closes. Otherwise no trades that day.
4. Liquidity screen: skip an ETF if its previous close is below $5. Skip it if
   its 14-day ATR is below 0.2% of the previous close.
5. ATR: 14-session simple average of the true range, computed from daily high,
   low and close, up to the previous session.
6. Judge 2 (RSI trend): 14-day RSI with simple moving averages of gains and
   losses on daily closes. The ETF passes only if its RSI was at least 40 on
   each of the previous 75 sessions and at least 70 on at least one of them.
7. Judge 3 (relative strength): the ETF's 60-session return to the previous
   close must exceed SPY's over the same window.
8. Judge 4 (sector breakout): the ETF's previous close must exceed the highest
   close of the 20 sessions before it.
9. An ETF is eligible only if it passes all four judges and the screen.
10. Entry direction: 09:30-09:35 bar close above its open -> long; below ->
    short; equal -> skip.
11. Stop: 1.5 x ATR from the fill price, checked against the bar close at the
    decision times 10:00, 10:30, ..., 15:30 (and close-1, where everything is
    flattened anyway); if breached, flatten.
12. Sizing: weight = 0.01 x price / (1.5 x ATR), magnitude capped at 0.20; if
    gross exposure exceeds 1.0, scale all weights down proportionally to 1.0.
13. Exit: flatten at 'close-1' every day. Do not re-enter after a stop that day.
14. Expect to be flat most days.

Implementation notes
* Daily highs, lows and closes are built from the 5-minute regular-hours bars
  (last close, max high, min low of each session), using only sessions strictly
  before the current one. Regular-hours highs/lows can differ slightly from
  consolidated daily bars.
* lookback = 17,000 five-minute bars (about 215 sessions), enough for the
  200-session SMA, the 75 RSI values (89 closes) and the 60-session return.
  If fewer than 200 complete prior sessions are available, no trade is taken.
  This is far more than the "about 700" guideline, which assumes daily bars;
  in sessions it is ~215, well inside the warm-up data from 2015.
* "price" in the sizing rule is the close of the 09:30-09:35 bar (the fill
  price is not known at decision time). The stop uses ctx.entry_price, the
  actual fill price.
* The close-1 decision is recognised as the only decision whose minute is 59
  (15:59, or 12:59 on early-close days). Entries happen only at 09:35, so a
  stopped-out ETF cannot be re-entered the same day.
* RSI with zero average loss is 100 (50 if gains are also zero). A NaN in any
  required value means the ETF (or, for SPY, the whole day) is skipped.
* Stops are close-based on 5-minute bars at the decision times only.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

REF = "SPY"
TRADABLE = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "XLRE"]

SMA_DAYS = 200
ATR_DAYS = 14
RSI_DAYS = 14
RSI_WINDOW = 75
RSI_FLOOR = 40.0
RSI_PEAK = 70.0
RS_DAYS = 60
BREAKOUT_DAYS = 20
MIN_PRICE = 5.0
MIN_ATR_FRAC = 0.002
STOP_ATR = 1.5
RISK = 0.01
MAX_WEIGHT = 0.20
MAX_GROSS = 1.0
STOP_TAIL_BARS = 78 * 22  # enough bars for 15+ complete prior sessions


def _daily(px: pd.DataFrame, today: pd.Timestamp):
    """Daily close, high, low (one column per ticker) for sessions before today."""
    prev = px.loc[px.index.normalize() < today]
    keys = prev.index.normalize()
    close = prev["close"].groupby(keys).last()
    high = prev["high"].groupby(keys).max()
    low = prev["low"].groupby(keys).min()
    return close, high, low


def _atr(close: pd.DataFrame, high: pd.DataFrame, low: pd.DataFrame) -> pd.Series:
    pc = close.shift(1)
    r1 = high - low
    r2 = (high - pc).abs()
    r3 = (low - pc).abs()
    tr = r1.where(r1 >= r2, r2)
    tr = tr.where(tr >= r3, r3)
    if len(tr) < ATR_DAYS + 1:
        return pd.Series(float("nan"), index=close.columns)
    return tr.iloc[-ATR_DAYS:].mean(skipna=False)


def _rsi(close: pd.DataFrame) -> pd.DataFrame:
    delta = close.diff()
    gain = delta.clip(lower=0.0).rolling(RSI_DAYS).mean()
    loss = (-delta).clip(lower=0.0).rolling(RSI_DAYS).mean()
    rsi = 100.0 - 100.0 / (1.0 + gain / loss)
    rsi = rsi.where(~((loss == 0.0) & (gain > 0.0)), 100.0)
    rsi = rsi.where(~((loss == 0.0) & (gain == 0.0)), 50.0)
    return rsi


class Strategy(BaseStrategy):
    universe = ["SPY", "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "XLRE"]
    rebalance = "I"
    lookback = 17000
    decision_times = ["09:35", "10:00", "10:30", "11:00", "11:30", "12:00", "12:30",
                      "13:00", "13:30", "14:00", "14:30", "15:00", "15:30", "close-1"]
    bar = "5Min"
    fields = ["open", "high", "low", "close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        t = ctx.time
        today = prices.index[-1].normalize()

        # close-1: flatten everything.
        if t.minute == 59:
            return {k: 0.0 for k in ctx.holdings} if ctx.holdings else None

        # 09:35: evaluate the judges and enter.
        if t.hour == 9 and t.minute == 35:
            return self._entries(prices, today)

        # Other times: close-based ATR stop check on held positions.
        if not ctx.holdings:
            return None
        tail = prices.iloc[-STOP_TAIL_BARS:]
        close_d, high_d, low_d = _daily(tail, today)
        atr = _atr(close_d, high_d, low_d)
        last = prices["close"].iloc[-1]
        out: dict[str, float | None] = {}
        stopped = False
        for tk, w in ctx.holdings.items():
            p0 = ctx.entry_price.get(tk)
            a = float(atr.get(tk, float("nan")))
            px = float(last.get(tk, float("nan")))
            if p0 is None or not (a == a) or not (px == px):
                out[tk] = None
                continue
            dist = STOP_ATR * a
            hit = px <= p0 - dist if w > 0 else px >= p0 + dist
            if hit:
                out[tk] = 0.0
                stopped = True
            else:
                out[tk] = None
        return out if stopped else None

    def _entries(self, prices: pd.DataFrame, today: pd.Timestamp) -> dict[str, float] | None:
        close_d, high_d, low_d = _daily(prices, today)
        if len(close_d) < SMA_DAYS:
            return None
        spy = close_d[REF]
        spy_sma = spy.iloc[-SMA_DAYS:].mean(skipna=False)
        spy_prev = float(spy.iloc[-1])
        if not (spy_prev == spy_prev) or not (spy_sma == spy_sma) or spy_prev <= spy_sma:
            return None
        spy_ret = spy_prev / float(spy.iloc[-RS_DAYS - 1]) - 1.0
        if not (spy_ret == spy_ret):
            return None

        atr = _atr(close_d, high_d, low_d)
        rsi = _rsi(close_d).iloc[-RSI_WINDOW:]
        today_bars = prices.loc[prices.index.normalize() == today]
        first_open = today_bars["open"].iloc[0]
        first_close = today_bars["close"].iloc[0]

        raw: dict[str, float] = {}
        for tk in TRADABLE:
            c = close_d[tk]
            prev = float(c.iloc[-1])
            a = float(atr[tk])
            if not (prev == prev) or not (a == a) or a <= 0.0:
                continue
            # Liquidity screen.
            if prev < MIN_PRICE or a < MIN_ATR_FRAC * prev:
                continue
            # Judge 2: RSI trend.
            r = rsi[tk]
            if r.isna().any() or (r < RSI_FLOOR).any() or r.max() < RSI_PEAK:
                continue
            # Judge 3: relative strength vs SPY.
            ret = prev / float(c.iloc[-RS_DAYS - 1]) - 1.0
            if not (ret == ret) or ret <= spy_ret:
                continue
            # Judge 4: breakout above the prior 20-session high close.
            prior_high = c.iloc[-BREAKOUT_DAYS - 1:-1].max(skipna=False)
            if not (prior_high == prior_high) or prev <= prior_high:
                continue
            # Direction from the first 5-minute bar.
            o = float(first_open[tk])
            cl = float(first_close[tk])
            if not (o == o) or not (cl == cl) or cl == o:
                continue
            sign = 1.0 if cl > o else -1.0
            size = min(RISK * cl / (STOP_ATR * a), MAX_WEIGHT)
            raw[tk] = sign * size

        if not raw:
            return None
        gross = sum(abs(w) for w in raw.values())
        scale = MAX_GROSS / gross if gross > MAX_GROSS else 1.0
        out = {tk: float(raw.get(tk, 0.0) * scale) for tk in TRADABLE}
        out[REF] = 0.0
        return out

"""QQQ buy-and-hold plus selective TQQQ 5-minute opening-range breakout.

Paper: Aziz, A. and Zarattini, C. (2026), "Invested All Day, Trading All Morning:
Combining QQQ Buy-and-Hold with Intraday TQQQ Opening-Range Trading", SSRN.
doi:10.2139/ssrn.7778440

Rules (meta.json "rules"):
1. Core position: the QQQ weight is +1.0 at all times, as part of every target
   the strategy returns.
2. Decision times (New York): 09:35, 10:00, 11:00, 12:00, 13:00, 14:00, 15:00
   and close-1 (15:59). Orders fill one minute later.
3. At 09:35, take the first 5-minute TQQQ candle (09:30-09:35) with open O,
   high H, low L, close C and volume V.
4. Direction: long if C > O (green candle), short if C < O (red candle); no
   TQQQ trade if C == O.
5. Filter 1: V must exceed the average first-5-minute TQQQ volume of the
   previous 20 sessions.
6. Filter 2: compute VWAP over the 09:30-09:35 bars as the sum of typical price
   (H+L+C)/3 times volume divided by total volume. Longs only if C > VWAP;
   shorts only if C < VWAP.
7. Filter 3: candle body |C-O| must be at least 0.5 * (H-L).
8. If all filters pass, set the TQQQ weight to +1.0 (long) or -1.0 (short),
   with QQQ staying at +1.0, so gross exposure is 2.0. Otherwise the TQQQ
   weight is 0.
9. Stop: with ATR14 the 14-day average daily true range of TQQQ computed from
   daily bars of prior sessions, the stop distance is 0.10 * ATR14 from the
   entry price (the 09:36 fill). At each later decision time, if a long's price
   is at or below entry minus the stop distance, or a short's price is at or
   above entry plus the stop distance, set the TQQQ weight to 0. No re-entry
   that day.
10. Exit: at close-1 set the TQQQ weight to 0, so TQQQ is flat overnight. At
    most one TQQQ trade per day.
11. The QQQ position stays at +1.0 throughout.

Implementation notes
* Bars are 5-minute bars (open, high, low, close, volume). The 09:30-09:35
  window is therefore a single bar (the one ending 09:35), so its VWAP is that
  bar's typical price; the code still computes it as sum(TP*V)/sum(V) over the
  opening-window bars.
* Filter 1 averages the first-bar volume of the 20 most recent prior sessions
  that have a bar ending 09:35 (days with a missing opening bar are skipped).
  No trade until 20 such sessions exist. Today's missing 09:35 bar = no trade.
* ATR14: daily high/low/close are aggregated from the 5-minute bars of prior
  sessions (the oldest, possibly truncated, session in the window is dropped);
  true range = max(H-L, |H-prevC|, |L-prevC|), averaged over the last 14 prior
  sessions. No trade if ATR14 cannot be computed.
* Entry price is ctx.entry_price["TQQQ"] (the actual 09:36 fill). The stop is
  checked against the latest completed 5-minute close at each hourly decision
  (not continuously).
* Entries happen only at the 09:35 decision, so there is at most one trade per
  day and no re-entry after a stop.
* close-1 is recognised as the decision whose minute is 59 (15:59, or 12:59 on
  early-close days, when the 13:00-15:00 decisions are skipped).
* When nothing fires the strategy returns None (QQQ drifts untouched); every
  target it does return contains QQQ = +1.0. The first decision always sets
  QQQ = +1.0.
* lookback = 2000 bars (about 25 full sessions) covers 20 prior opening bars
  and 15 prior daily bars.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

CORE = "QQQ"
TRADE = "TQQQ"
CORE_WEIGHT = 1.0
TRADE_WEIGHT = 1.0
VOL_DAYS = 20
ATR_DAYS = 14
STOP_ATR_FRACTION = 0.10
BODY_FRACTION = 0.5


class Strategy(BaseStrategy):
    universe = ["QQQ", "TQQQ"]
    rebalance = "I"
    decision_times = ["09:35", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "close-1"]
    bar = "5Min"
    fields = ["open", "high", "low", "close", "volume"]
    lookback = 2000

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        now = pd.Timestamp(ctx.time)
        today = now.normalize()
        idx = prices.index
        days = idx.normalize()
        held = float(ctx.holdings.get(TRADE, 0.0))
        core_missing = CORE not in ctx.holdings

        # close-1: flat TQQQ overnight
        if now.minute == 59:
            if held != 0.0 or core_missing:
                return {CORE: CORE_WEIGHT, TRADE: 0.0}
            return None

        # 09:35: opening-range entry
        if now.hour == 9 and now.minute == 35:
            target = self._entry_signal(prices, days, today)
            if target == 0.0 and held == 0.0 and not core_missing:
                return None
            return {CORE: CORE_WEIGHT, TRADE: target}

        # hourly decisions: stop check
        if held != 0.0:
            entry = ctx.entry_price.get(TRADE)
            closes = prices["close"][TRADE].dropna()
            atr = self._atr(prices, days, today)
            if entry is not None and len(closes) > 0 and not math.isnan(atr):
                price = float(closes.iloc[-1])
                stop = STOP_ATR_FRACTION * atr
                if (held > 0 and price <= entry - stop) or (held < 0 and price >= entry + stop):
                    return {CORE: CORE_WEIGHT, TRADE: 0.0}
        if core_missing:
            return {CORE: CORE_WEIGHT, TRADE: None}
        return None

    def _entry_signal(self, prices: pd.DataFrame, days: pd.DatetimeIndex, today: pd.Timestamp) -> float:
        idx = prices.index
        is_open_bar = (idx.hour == 9) & (idx.minute == 35)
        vol = prices["volume"][TRADE]
        first_today = is_open_bar & (days == today)
        if not first_today.any():
            return 0.0
        o = float(prices["open"][TRADE][first_today].iloc[0])
        h = float(prices["high"][TRADE][first_today].iloc[0])
        l = float(prices["low"][TRADE][first_today].iloc[0])
        c = float(prices["close"][TRADE][first_today].iloc[0])
        v = float(vol[first_today].iloc[0])
        if any(math.isnan(x) for x in (o, h, l, c, v)) or c == o:
            return 0.0
        direction = 1.0 if c > o else -1.0

        # Filter 1: volume above the 20 prior sessions' opening-bar average
        past = vol[is_open_bar & (days < today)].dropna()
        if len(past) < VOL_DAYS:
            return 0.0
        if not v > float(past.iloc[-VOL_DAYS:].mean()):
            return 0.0

        # Filter 2: VWAP of the 09:30-09:35 bars
        window = (days == today) & ((idx.hour * 60 + idx.minute) <= 9 * 60 + 35)
        tp = (prices["high"][TRADE][window] + prices["low"][TRADE][window]
              + prices["close"][TRADE][window]) / 3.0
        wv = vol[window]
        total = float(wv.sum())
        if not total > 0.0:
            return 0.0
        vwap = float((tp * wv).sum()) / total
        if direction > 0 and not c > vwap:
            return 0.0
        if direction < 0 and not c < vwap:
            return 0.0

        # Filter 3: decisive body
        if abs(c - o) < BODY_FRACTION * (h - l):
            return 0.0

        # stop must be computable
        atr = self._atr(prices, days, today)
        if math.isnan(atr) or atr <= 0.0:
            return 0.0
        return direction * TRADE_WEIGHT

    def _atr(self, prices: pd.DataFrame, days: pd.DatetimeIndex, today: pd.Timestamp) -> float:
        prior = days < today
        if not prior.any():
            return math.nan
        frame = pd.DataFrame(
            {
                "h": prices["high"][TRADE][prior].to_numpy(),
                "l": prices["low"][TRADE][prior].to_numpy(),
                "c": prices["close"][TRADE][prior].to_numpy(),
                "d": days[prior],
            }
        ).dropna()
        daily = frame.groupby("d", sort=True).agg(h=("h", "max"), l=("l", "min"), c=("c", "last"))
        daily = daily.iloc[1:]  # oldest session in the window may be truncated
        if len(daily) < ATR_DAYS + 1:
            return math.nan
        prev = daily["c"].shift(1)
        tr = pd.concat(
            [daily["h"] - daily["l"], (daily["h"] - prev).abs(), (daily["l"] - prev).abs()],
            axis=1,
        ).max(axis=1)
        value = float(tr.iloc[-ATR_DAYS:].mean())
        return value if math.isfinite(value) else math.nan

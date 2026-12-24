"""BTC Bollinger-Keltner squeeze breakout with ATR exits.

Paper: Zeko, V. (2026), "Building the Bar Before the Model: A Pre-Registered
Evaluation of a Retail Crypto Strategy", Zenodo. doi:10.5281/zenodo.24807842

Rules (meta.json "rules"):
1. Data: 60-minute BTC-USD bars (open, high, low, close). Aggregate them into
   4-hour bars on UTC boundaries (00:00-04:00, ..., 20:00-24:00). Bar high = max
   of highs, low = min of lows, close = last close. Use only completed 4-hour bars.
2. Decision times: 04:00, 08:00, 12:00, 16:00, 20:00 and 'close' (24:00 UTC).
   Each decision uses the 4-hour bar that has just completed.
3. Indicators on 4-hour bars: Bollinger Bands = 20-bar SMA of close +/- 2 x
   20-bar standard deviation of close. Keltner Channels = 20-bar EMA of close
   +/- 1.5 x ATR(20). ATR(n) = n-bar simple average of the true range, true
   range = max(high - low, |high - prev close|, |low - prev close|).
   Bandwidth = (upper BB - lower BB) / 20-bar SMA.
4. Squeeze: a bar is 'in squeeze' when upper BB < upper KC and lower BB > lower KC.
5. Upward release event at bar t: (a) bar t not in squeeze, (b) bars t-3, t-2,
   t-1 all in squeeze, (c) the minimum bandwidth over those squeeze bars ranks
   at or below the 20th percentile of bandwidth over the last 120 bars
   (inclusive of bar t-1), and (d) close of bar t > 20-bar SMA.
6. Buy state: true at a 4-hour bar when an upward release event happened within
   the last 12 completed 4-hour bars (48 hours, including the current bar) and the current
   close is above the 20-bar SMA.
7. Entry, only at the 'close' decision (24:00 UTC) while flat: enter when the
   buy state is true today at 24:00 and was also true at the previous day's
   24:00 evaluation. Both confirmations must refer to the same release event or
   to release events after the last exit. Weight 1.0. Record entry price and
   ATR(14) on 4-hour bars at entry.
8. Exit, checked at every decision while long: latest 4-hour close <= entry
   price - 1.5 x ATR14_at_entry (stop) or >= entry price + 3.0 x ATR14_at_entry
   (target) -> weight 0. Stop and target are fixed at entry, never trailed.
9. After an exit, a new entry needs a fresh upward release event after the exit
   bar. No shorts. While flat, capital stays in cash.

Implementation notes
* 4-hour bars: each 60-minute bar (indexed by its end time) is assigned to the
  UTC 4-hour bucket containing its start. The newest bucket is dropped unless
  its last hourly bar ends exactly at the bucket's end (i.e. it is complete).
* lookback = 720 hourly bars (30 days = 180 four-hour bars), the most the
  intraday data history (from 2017-12-01) allows for the first decision. It
  covers the 120-bar bandwidth rank plus the 20-bar indicator warm-up.
* Bollinger standard deviation is the population standard deviation (ddof=0),
  the usual Bollinger convention. The EMA is the recursive EMA with
  alpha = 2/21 seeded at the first bar of the window (adjust=False).
* Percentile rank = fraction of the 120 bandwidth values of bars t-120..t-1
  that are <= the minimum squeeze bandwidth; condition (c) is rank <= 0.20.
* "Last 12 completed 4-hour bars" and "bars t-3..t-1" count 4-hour bars.
  The previous day's 24:00 evaluation is the 4-hour bar ending exactly 24 hours
  before the current one; if it is missing, there is no entry.
* The strategy keeps no state between calls. The current position, its entry
  price (the actual fill) and entry time come from ctx. ATR14_at_entry is
  recomputed as ATR(14) at the last 4-hour bar ending at or before the entry
  time (the 20:00-24:00 bar evaluated at the entry decision). If that bar is not
  in the window (a position held for more than ~30 days), the earliest
  available ATR(14) in the window is used.
* The time of the last exit (needed for rules 7 and 9) is not in ctx, so it is
  reconstructed by simulating the rules over the window, starting flat, with
  each simulated entry priced at the 24:00 4-hour close. The two daily
  confirmations look at 48-hour windows that overlap by 24 hours, so they can
  share one release event; the rule reduces to "each confirmation is backed by a release
  event after the last exit bar".
* Stops and targets are close-based: checked on the latest completed 4-hour
  close at each decision, not intrabar.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "BTC-USD"
BB_N = 20
BB_K = 2.0
KC_N = 20
KC_K = 1.5
ATR_ENTRY_N = 14
SQUEEZE_BARS = 3
BW_RANK_N = 120
BW_PCTL = 0.20
RELEASE_WINDOW = 12
STOP_ATR = 1.5
TARGET_ATR = 3.0
FOUR_H = pd.Timedelta(hours=4)
ONE_H = pd.Timedelta(minutes=60)
ONE_DAY = pd.Timedelta(days=1)


def _align(ts: pd.Timestamp, index: pd.DatetimeIndex) -> pd.Timestamp:
    ts = pd.Timestamp(ts)
    if index.tz is None and ts.tzinfo is not None:
        return ts.tz_convert("UTC").tz_localize(None)
    if index.tz is not None and ts.tzinfo is None:
        return ts.tz_localize(index.tz)
    return ts


def _four_hour_bars(prices: pd.DataFrame) -> pd.DataFrame:
    hourly = pd.DataFrame(
        {
            "high": prices["high"][TICKER].to_numpy(dtype=float),
            "low": prices["low"][TICKER].to_numpy(dtype=float),
            "close": prices["close"][TICKER].to_numpy(dtype=float),
            "end": prices.index,
        }
    ).dropna()
    if hourly.empty:
        return hourly
    starts = pd.DatetimeIndex(hourly["end"]) - ONE_H
    hourly["bucket"] = starts.floor("4h")
    bars = hourly.groupby("bucket").agg(
        high=("high", "max"), low=("low", "min"), close=("close", "last"), end=("end", "max")
    )
    bars.index = pd.DatetimeIndex(bars.index) + FOUR_H
    if len(bars) > 0 and bars["end"].iloc[-1] < bars.index[-1]:
        bars = bars.iloc[:-1]
    return bars[["high", "low", "close"]]


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "I"
    decision_times = ["04:00", "08:00", "12:00", "16:00", "20:00", "close"]
    bar = "60Min"
    fields = ["high", "low", "close"]
    lookback = 720  # 30 days of hourly bars = 180 four-hour bars

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        bars = _four_hour_bars(prices)
        n = len(bars)
        if n < BW_RANK_N + BB_N + SQUEEZE_BARS + 1:
            return None

        close = bars["close"]
        high, low = bars["high"], bars["low"]
        sma = close.rolling(BB_N).mean()
        sd = close.rolling(BB_N).std(ddof=0)
        ubb, lbb = sma + BB_K * sd, sma - BB_K * sd
        prev = close.shift(1)
        tr = pd.concat([high - low, (high - prev).abs(), (low - prev).abs()], axis=1).max(axis=1)
        atr20 = tr.rolling(KC_N).mean()
        atr14 = tr.rolling(ATR_ENTRY_N).mean().to_numpy(dtype=float)
        ema = close.ewm(span=KC_N, adjust=False).mean()
        ukc, lkc = ema + KC_K * atr20, ema - KC_K * atr20
        bw = ((ubb - lbb) / sma).to_numpy(dtype=float)
        sq = ((ubb < ukc) & (lbb > lkc)).to_numpy(dtype=bool)
        c = close.to_numpy(dtype=float)
        s = sma.to_numpy(dtype=float)
        above = np.isfinite(s) & (c > s)

        # Upward release events (rule 5).
        rel = np.zeros(n, dtype=bool)
        for t in range(BW_RANK_N, n):
            if sq[t] or not above[t] or not sq[t - SQUEEZE_BARS:t].all():
                continue
            hist = bw[t - BW_RANK_N:t]
            if not np.isfinite(hist).all():
                continue
            m = float(np.min(bw[t - SQUEEZE_BARS:t]))
            rel[t] = float(np.mean(hist <= m)) <= BW_PCTL

        def buy_valid(i: int, last_exit: int) -> bool:
            if i < 0 or not above[i]:
                return False
            lo = max(i - RELEASE_WINDOW + 1, last_exit + 1, 0)
            return bool(rel[lo:i + 1].any())

        t = n - 1
        idx = bars.index
        held = float(ctx.holdings.get(TICKER, 0.0))

        # Long: check close-based stop and target (rule 8).
        if held > 0.0:
            entry_price = float(ctx.entry_price.get(TICKER, np.nan))
            entry_time = ctx.entry_date.get(TICKER)
            atr_e = np.nan
            if entry_time is not None:
                pos = int(idx.searchsorted(_align(entry_time, idx), side="right")) - 1
                if pos >= 0:
                    atr_e = atr14[pos]
            if not np.isfinite(atr_e):
                valid = atr14[np.isfinite(atr14)]
                atr_e = float(valid[0]) if len(valid) else np.nan
            if not (np.isfinite(entry_price) and np.isfinite(atr_e)):
                return None
            if c[t] <= entry_price - STOP_ATR * atr_e or c[t] >= entry_price + TARGET_ATR * atr_e:
                return {TICKER: 0.0}
            return None

        # Flat: entries only at the 24:00 UTC decision (rule 7).
        day_end = (idx.hour == 0) & (idx.minute == 0)
        if not ctx.is_close or not day_end[t]:
            return None
        prev_day = idx.get_indexer(idx - ONE_DAY)

        # Reconstruct the last exit bar by simulating the rules over bars before t.
        last_exit = -1
        long_pos = False
        ep = atr_e_sim = np.nan
        for i in range(t):
            if long_pos:
                if c[i] <= ep - STOP_ATR * atr_e_sim or c[i] >= ep + TARGET_ATR * atr_e_sim:
                    long_pos = False
                    last_exit = i
            elif (
                day_end[i]
                and np.isfinite(atr14[i])
                and buy_valid(i, last_exit)
                and buy_valid(int(prev_day[i]), last_exit)
            ):
                long_pos = True
                ep, atr_e_sim = c[i], atr14[i]

        if buy_valid(t, last_exit) and buy_valid(int(prev_day[t]), last_exit):
            return {TICKER: 1.0}
        return None

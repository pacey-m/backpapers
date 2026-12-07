"""RSI(14) oversold mean reversion on 4-hour Bitcoin and Ether bars.

Paper: Kalwar, M. A. (2026), "Simple Rule-Based Trading Strategies on Bitcoin
and Ether: A Reproducible Backtest with Out-of-Sample, Walk-Forward and
Parameter-Stability Checks, and a Testnet-Only Paper-Trading Bot", Zenodo.
doi:10.5281/zenodo.24689182

Rules (meta.json "rules"):
1. Universe: BTC-USD and ETH-USD. Each coin has its own sleeve of 50% of NAV,
   and the sleeves are managed independently. The strategy is long-only and
   never shorts.
2. Data: 60-minute bars (open, high, low, close) on the crypto UTC calendar.
   Build 4-hour bars by aggregating four consecutive hourly bars aligned to
   00:00, 04:00, 08:00, 12:00, 16:00 and 20:00 UTC. For each 4-hour bar:
   open = first hourly open, high = max of the hourly highs, low = min of the
   hourly lows, close = last hourly close.
3. Decision times: 04:00, 08:00, 12:00, 16:00, 20:00 UTC and 'close'
   (24:00 UTC), i.e. right after each 4-hour bar completes. Each order fills
   one minute later; a decision at 'close' fills at the next day's open.
4. Indicator: RSI with a 14-bar period on 4-hour closes, using Wilder
   smoothing (exponential averages of gains and losses with alpha = 1/14).
   Compute it over the most recent 250 completed 4-hour bars.
5. Volatility: ATR with a 14-bar period on 4-hour bars, using Wilder
   smoothing. True range = max(high - low, |high - previous close|,
   |low - previous close|).
6. Entry: if a coin is flat and RSI(14) of the just-completed 4-hour bar is
   below 30, buy it. Stop price = last 4-hour close - 2 x ATR(14). Stop
   distance d = 2 x ATR(14) / last close. Target weight = min(0.5, 0.01 / d),
   so the stop risks about 1% of total NAV and the coin never exceeds its 50%
   sleeve. Record the entry stop price; it stays fixed for the life of the
   trade.
7. Exit: if a coin is held, sell the whole position (weight 0) when the
   just-completed 4-hour close is at or below the recorded stop price, or when
   RSI(14) is above 50.
8. Holding: while a coin is held and no exit condition fires, return 'no
   change' for it, so the position is not resized and drifts with price.
   While it is flat and no entry fires, its weight stays 0. A position exited
   at a decision time cannot be re-entered at that same decision time.
9. Unused capital stays in cash, which earns nothing. Gross exposure is at
   most 1.0 (no leverage).

Implementation notes
* Lookback: Coinbase intraday data starts 2017-12-01, which leaves at most 744
  hourly bars of warm-up before the backtest starts, so lookback = 720 hourly
  bars (180 4-hour bars). Rule 4's 250-bar window is therefore capped at the
  ~180 completed 4-hour bars available. With Wilder smoothing (alpha = 1/14)
  the weight left on the seed after 180 bars is (13/14)^180 ~ 2e-6, so RSI and
  ATR are numerically the same as over 250 bars.
* 4-hour bars: hourly bars are indexed by their END time, so each hourly bar
  is assigned to the 4-hour bar ending at ``index.ceil("4h")`` (the bar ending
  04:00 holds the hourly bars ending 01:00-04:00; the bar ending 24:00 is
  labelled 00:00 of the next day). A partial 4-hour bar at the start of the
  window is dropped. Later 4-hour bars with a missing hour (data gap) are
  aggregated from the hours available. The open is not needed by any rule, so
  only high, low and close are loaded.
* Wilder smoothing is ``ewm(alpha=1/14, adjust=False)`` seeded with the first
  available value of the window (the first true range is high - low).
  RSI edge cases: average loss 0 gives RSI 100; both averages 0 give RSI 50.
* No new entry is taken with fewer than 60 completed 4-hour bars, or when RSI
  or ATR is NaN. ATR = 0 sets the weight to the 0.5 cap.
* The strategy keeps no state. The fixed entry stop is rebuilt at every
  decision from ``ctx.entry_date``: the entry decision is the 4-hour boundary
  at or before the fill time (fills are one minute after the decision), and
  the stop is recomputed exactly as at entry (close - 2 x ATR over the 4-hour
  bars in the window ending at that boundary). This needs at least 60 4-hour
  bars before the entry bar inside the 180-bar window, so the stop is rebuilt
  for trades held up to ~120 4-hour bars (~20 days). For trades held longer
  (or entered too early in the window) the stop cannot be rebuilt and only the
  RSI exit applies; such long holds are rare because RSI above 50 ends a trade.
* Stops are close-based: checked only on completed 4-hour closes at decision
  times.
* Rule 9 (gross at most 1.0): a new entry is capped at 1 minus the current
  (drifted) weight of the other coin if that one is kept, so a drifted
  position can never push the portfolio into leverage. Otherwise the rule
  min(0.5, 0.01 / d) applies unchanged. When both coins enter at the same
  decision each is sized independently (both at most 0.5).
* A coin with no change gets ``None`` (kept as is, not traded); if neither
  coin changes, the whole decision returns ``None``.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RSI_PERIOD = 14
ATR_PERIOD = 14
WINDOW = 250          # 4-hour bars used for RSI and ATR (capped by the lookback)
MIN_BARS = 60         # minimum completed 4-hour bars for a new entry
OVERSOLD = 30.0
EXIT_RSI = 50.0
ATR_MULT = 2.0
RISK = 0.01           # fraction of NAV lost at the stop
SLEEVE = 0.5          # maximum weight per coin
MAX_GROSS = 1.0


def _four_hour_bars(prices: pd.DataFrame, ticker: str) -> pd.DataFrame:
    """Aggregate hourly bars (indexed by end time) into UTC-aligned 4-hour bars."""
    hourly = pd.DataFrame(
        {
            "high": prices["high"][ticker],
            "low": prices["low"][ticker],
            "close": prices["close"][ticker],
        }
    ).dropna()
    if hourly.empty:
        return hourly
    grouped = hourly.groupby(hourly.index.ceil("4h"))
    bars = pd.DataFrame(
        {
            "high": grouped["high"].max(),
            "low": grouped["low"].min(),
            "close": grouped["close"].last(),
            "n": grouped["close"].count(),
        }
    )
    if int(bars["n"].iloc[0]) < 4:
        bars = bars.iloc[1:]
    return bars


def _indicators(bars: pd.DataFrame) -> tuple[float, float, float]:
    """RSI(14), ATR(14) and close of the last bar, over the last WINDOW bars."""
    b = bars.iloc[-WINDOW:]
    close = b["close"]
    if len(b) < 2:
        return math.nan, math.nan, float(close.iloc[-1]) if len(b) else math.nan

    delta = close.diff()
    alpha_rsi = 1.0 / RSI_PERIOD
    avg_gain = float(delta.clip(lower=0.0).ewm(alpha=alpha_rsi, adjust=False).mean().iloc[-1])
    avg_loss = float((-delta).clip(lower=0.0).ewm(alpha=alpha_rsi, adjust=False).mean().iloc[-1])
    if not (math.isfinite(avg_gain) and math.isfinite(avg_loss)):
        rsi = math.nan
    elif avg_loss == 0.0:
        rsi = 50.0 if avg_gain == 0.0 else 100.0
    else:
        rsi = 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)

    prev_close = close.shift(1)
    true_range = pd.concat(
        [
            b["high"] - b["low"],
            (b["high"] - prev_close).abs(),
            (b["low"] - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    atr = float(true_range.ewm(alpha=1.0 / ATR_PERIOD, adjust=False).mean().iloc[-1])
    return rsi, atr, float(close.iloc[-1])


def _entry_stop(bars: pd.DataFrame, entered: pd.Timestamp | None) -> float:
    """Rebuild the fixed stop recorded at entry (NaN if it cannot be rebuilt)."""
    if entered is None or bars.empty:
        return math.nan
    key = pd.Timestamp(entered)
    tz = bars.index.tz
    if key.tz is None and tz is not None:
        key = key.tz_localize(tz)
    elif key.tz is not None and tz is None:
        key = key.tz_convert(None)
    elif key.tz is not None and tz is not None:
        key = key.tz_convert(tz)
    key = key.floor("4h")
    upto = bars.loc[bars.index <= key]
    if len(upto) < MIN_BARS:
        return math.nan
    _, atr, close = _indicators(upto)
    if not (math.isfinite(atr) and math.isfinite(close)):
        return math.nan
    return close - ATR_MULT * atr


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "I"
    decision_times = ["04:00", "08:00", "12:00", "16:00", "20:00", "close"]
    bar = "60Min"
    fields = ["high", "low", "close"]
    lookback = 720

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        candidates: dict[str, tuple[float, float, float]] = {}
        committed = 0.0
        changed = False

        # Pass 1: exits and holds for held coins; collect entry candidates.
        for t in self.universe:
            out[t] = None
            bars = _four_hour_bars(prices, t)
            if bars.empty:
                committed += max(float(ctx.holdings.get(t, 0.0)), 0.0)
                continue
            rsi, atr, close = _indicators(bars)
            held = float(ctx.holdings.get(t, 0.0))
            if held != 0.0:
                stop = _entry_stop(bars, ctx.entry_date.get(t))
                hit_stop = math.isfinite(stop) and math.isfinite(close) and close <= stop
                rsi_exit = math.isfinite(rsi) and rsi > EXIT_RSI
                if hit_stop or rsi_exit:
                    out[t] = 0.0
                    changed = True
                else:
                    committed += max(held, 0.0)
            elif len(bars) >= MIN_BARS:
                candidates[t] = (rsi, atr, close)

        # Pass 2: entries for flat coins.
        for t in self.universe:
            if t not in candidates:
                continue
            rsi, atr, close = candidates[t]
            if not (math.isfinite(rsi) and math.isfinite(atr) and math.isfinite(close)):
                continue
            if close <= 0.0 or rsi >= OVERSOLD:
                continue
            d = ATR_MULT * atr / close
            w = SLEEVE if d <= 0.0 else min(SLEEVE, RISK / d)
            w = min(w, max(MAX_GROSS - committed, 0.0))
            if w > 0.0:
                out[t] = float(w)
                committed += w
                changed = True

        return out if changed else None

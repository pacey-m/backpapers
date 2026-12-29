"""4-hour RSI pullback buying on Bitcoin and Ether.

Paper: Kalwar, M. A. (2026), "Simple Rule-Based Trading Strategies on Bitcoin and
Ether: A Reproducible Backtest with Out-of-Sample, Walk-Forward and
Parameter-Stability Checks, and a Testnet-Only Paper-Trading Bot", Zenodo.
doi:10.5281/zenodo.24689182

Rules (meta.json "rules"):
1. Trade BTC-USD and ETH-USD independently, long or flat only. Each coin owns a
   fixed 50% of NAV (our choice: the paper backtests each coin on its own equity).
2. Build 4-hour bars aligned to 00:00, 04:00, 08:00, 12:00, 16:00 and 20:00 UTC
   from 60-minute bars. On the 4-hour closes compute RSI with period 14 (Wilder
   smoothing, our choice), a 200-bar exponential moving average of the close, and
   the average true range (14 bars, Wilder smoothing, our choice). Entry and
   RSI-exit signals are evaluated only when a 4-hour bar closes, and orders fill
   one minute later.
3. Entry: if the coin is flat and, at a 4-hour close, RSI(14) is below 35 and the
   close is above the 200-bar EMA, buy.
4. Size at entry: the stop distance is 3 times the ATR of the signal bar. The
   coin's weight is 0.5 x min(1, 0.01 x close / stop distance), so that a
   stop-out loses about 1% of that coin's capital, with no leverage. The weight
   is not resized while the position is open (our choice).
5. RSI exit: if the coin is held and RSI(14) at a 4-hour close is above 65, sell
   the whole position.
6. Stop: the stop price is fixed at the entry fill price minus 3 times the signal
   bar's ATR and does not trail. It is checked at every hourly decision time
   (01:00 to 23:00 and the 24:00 close): if the low of the last 60-minute bar is
   at or below the stop, sell the whole position.
7. Otherwise make no change. After any exit, a new entry is possible only at a
   later 4-hour close (our choice). Capital not invested stays in cash. The rule
   is expected to be out of the market most of the time.

Implementation notes
* A 4-hour bar is labelled by its end time and holds the hourly bars ending in
  the 4 hours up to it (high = max, low = min, close = last). Missing hours are
  tolerated. A bar still in progress is never used. (The oldest bar in the
  window can be cut short by the window's start.) A signal needs the 4-hour bar
  that has just closed to be present.
* lookback = 744 hourly bars (31 days, about 186 4-hour bars): the most that
  the intraday data, which starts on 2017-12-01, can fill before 2018.
* Limitation: the 200-bar EMA is therefore not fully warmed up. It uses
  alpha = 2/201 over the window, seeded with the oldest close, which carries
  about 16% of the weight. No entry is made with fewer than 180 4-hour bars.
* RSI and ATR use alpha = 1/14. RSI is 100 when the average loss is zero.
* The signal bar of an open position is the last 4-hour bar closed by the time of
  the entry fill. The stop uses its ATR and ctx.entry_price. (For a position
  older than the whole window, the oldest ATR available stands in.)
* The stop is only checked on an hourly bar that ends after the entry fill. It
  sells at the price one minute after the check, not at the stop price.
* A coin with no signal is returned as None, so it is not traded.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

COIN_SHARE = 0.5
RSI_PERIOD = 14
RSI_ENTRY = 35.0
RSI_EXIT = 65.0
EMA_SPAN = 200
ATR_PERIOD = 14
STOP_ATR = 3.0
RISK_PER_TRADE = 0.01
MIN_BARS = 180


def four_hour_bars(prices: pd.DataFrame, ticker: str, cutoff: pd.Timestamp) -> pd.DataFrame:
    """Completed 4-hour high/low/close bars, indexed by end time."""
    hourly = pd.DataFrame({f: prices[f][ticker] for f in ("high", "low", "close")}).dropna()
    bars = hourly.groupby(hourly.index.ceil("4h")).agg(
        {"high": "max", "low": "min", "close": "last"}
    )
    return bars.loc[bars.index <= cutoff]


def wilder_rsi(close: pd.Series) -> float:
    delta = close.diff()
    gain = delta.clip(lower=0.0).ewm(alpha=1.0 / RSI_PERIOD, adjust=False).mean()
    loss = (-delta).clip(lower=0.0).ewm(alpha=1.0 / RSI_PERIOD, adjust=False).mean()
    last_gain = float(gain.iloc[-1])
    last_loss = float(loss.iloc[-1])
    if last_loss == 0.0:
        return 100.0
    return 100.0 - 100.0 / (1.0 + last_gain / last_loss)


def wilder_atr(bars: pd.DataFrame) -> pd.Series:
    previous = bars["close"].shift(1)
    true_range = pd.concat(
        [
            bars["high"] - bars["low"],
            (bars["high"] - previous).abs(),
            (bars["low"] - previous).abs(),
        ],
        axis=1,
    ).max(axis=1)
    return true_range.ewm(alpha=1.0 / ATR_PERIOD, adjust=False).mean()


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "I"
    decision_times = [f"{hour:02d}:00" for hour in range(1, 24)] + ["close"]
    bar = "60Min"
    fields = ["high", "low", "close"]
    lookback = 744

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        at_four_hour_close = ctx.is_close or (ctx.time.hour % 4 == 0 and ctx.time.minute == 0)
        cutoff = ctx.time.ceil("4h") if ctx.is_close else ctx.time.floor("4h")

        changes: dict[str, float] = {}
        for ticker in self.universe:
            if ctx.holdings.get(ticker, 0.0) != 0.0:
                if self._should_exit(prices, ctx, ticker, cutoff, at_four_hour_close):
                    changes[ticker] = 0.0
            elif at_four_hour_close:
                weight = self._entry_weight(prices, ticker, cutoff)
                if weight > 0.0:
                    changes[ticker] = weight

        if not changes:
            return None
        return {t: changes.get(t) for t in self.universe}

    def _entry_weight(self, prices: pd.DataFrame, ticker: str, cutoff: pd.Timestamp) -> float:
        """Target weight for a flat coin at a 4-hour close (0.0 = no entry)."""
        bars = four_hour_bars(prices, ticker, cutoff)
        if len(bars) < MIN_BARS or bars.index[-1] != cutoff:
            return 0.0
        close = float(bars["close"].iloc[-1])
        ema = float(bars["close"].ewm(span=EMA_SPAN, adjust=False).mean().iloc[-1])
        if not (close > ema and wilder_rsi(bars["close"]) < RSI_ENTRY):
            return 0.0
        stop_distance = STOP_ATR * float(wilder_atr(bars).iloc[-1])
        if not stop_distance > 0.0:
            return 0.0
        return COIN_SHARE * min(1.0, RISK_PER_TRADE * close / stop_distance)

    def _should_exit(
        self,
        prices: pd.DataFrame,
        ctx: Context,
        ticker: str,
        cutoff: pd.Timestamp,
        at_four_hour_close: bool,
    ) -> bool:
        """True if the stop or, at a 4-hour close, the RSI exit fires."""
        bars = four_hour_bars(prices, ticker, cutoff)
        if bars.empty:
            return False

        entry_time = ctx.entry_date[ticker]
        low = prices["low"][ticker].dropna()
        if low.index[-1] > entry_time:
            signal_bar = max(int(bars.index.searchsorted(entry_time, side="right")) - 1, 0)
            atr = float(wilder_atr(bars).iloc[signal_bar])
            stop = ctx.entry_price[ticker] - STOP_ATR * atr
            if float(low.iloc[-1]) <= stop:
                return True

        if at_four_hour_close and bars.index[-1] == cutoff:
            return wilder_rsi(bars["close"]) > RSI_EXIT
        return False

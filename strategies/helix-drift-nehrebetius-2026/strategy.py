"""Helix Drift: range-filtered mean reversion in major currency pairs.

Paper: Dom Inwestycyjny Nehrebetius S.A. (2026), "RiskAnalysisVector: a
trade-filtering layer for rule-based crypto and FX strategies — a 12-month
own-account study", Zenodo. doi:10.5281/zenodo.24573856

Rules (meta.json "rules"):
1. Trade EUR_USD, GBP_USD and USD_JPY, each handled independently and evaluated
   at every daily close. A pair is long, short or flat.
2. For each pair, compute the simple average and the population standard
   deviation of the last 20 daily closes, including today's.
3. Compute a 14-period Wilder ADX from closes only: +DM = max(close change, 0),
   -DM = max(-close change, 0), true range = absolute close change.
   Wilder-smooth all three over 14 sessions, form +DI, -DI and
   DX = 100 x |+DI - -DI| / (+DI + -DI), then Wilder-smooth DX over 14 sessions.
4. Entry, only for a flat pair and only when ADX is below 20: if today's close is
   more than 2 standard deviations above the 20-day average, go short; if it is
   more than 2 standard deviations below, go long. Otherwise stay flat. There is
   no exit at the average and the ADX filter does not close open trades.
5. Stop: ATR = 2 x the 14-period Wilder average of absolute close changes, taken
   at the signal date and fixed for the trade. Close a long when the daily close
   is at or below the entry price minus 2 x ATR. Close a short when the close is
   at or above the entry price plus 2 x ATR.
6. Time exit: close the position so that the exit fills 7 sessions after the
   entry fill, that is, order the exit on the 6th session after the entry date.
   A pair closed today cannot be re-entered until the next session.
7. Size each trade so that hitting the stop loses 1% of NAV: absolute weight =
   0.01 / (2 x ATR / close), using signal-date values. If the absolute weights of
   all open trades would exceed 1, scale them all down proportionally to sum
   to 1. Unused capital stays in cash. Return "no change" on days with no entry
   or exit.

Implementation notes
* The stop is close-based: it is checked on daily closes only. It is measured
  from the engine's entry price.
* Wilder smoothing is seeded with the simple mean of the first 14 values. DX is 0
  when +DI + -DI is zero. "All available history" is the 500-session window, long
  enough that the seed has no material effect. No trading with fewer than 100
  sessions of history.
* The signal date of an open trade is the session before its entry date. Its ATR
  and size are recomputed from the closes up to that date.
* On any day with an entry or exit, the full weight vector is returned: open
  trades are reset to their signal-date size, then the gross cap is applied.
* A pair held at today's close is never considered for entry today, so a pair
  being closed can only be re-entered from the next session.
* A positive weight is long the base currency (long USD_JPY is long dollars).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

BAND_WINDOW = 20
BAND_STDS = 2.0
PERIOD = 14
ADX_MAX = 20.0
ATR_MULT = 2.0       # ATR = 2 x Wilder average of absolute close changes
STOP_ATRS = 2.0      # stop distance = 2 x ATR
EXIT_AFTER = 6       # sessions after entry on which the time exit is ordered
RISK = 0.01
MAX_GROSS = 1.0
MIN_HISTORY = 100


def _wilder(values: pd.Series) -> pd.Series:
    """Wilder smoothing, seeded with the mean of the first PERIOD values."""
    seeded = values.iloc[PERIOD - 1:].copy()
    seeded.iloc[0] = values.iloc[:PERIOD].mean()
    return seeded.ewm(alpha=1.0 / PERIOD, adjust=False).mean()


def _adx(close: pd.Series) -> float:
    change = close.diff().iloc[1:]
    true_range = _wilder(change.abs())
    plus_di = 100.0 * _wilder(change.clip(lower=0.0)) / true_range
    minus_di = 100.0 * _wilder((-change).clip(lower=0.0)) / true_range
    total = plus_di + minus_di
    dx = (100.0 * (plus_di - minus_di).abs() / total).where(total > 0.0, 0.0)
    return float(_wilder(dx).iloc[-1])


def _atr(close: pd.Series) -> float:
    change = close.diff().iloc[1:]
    return ATR_MULT * float(_wilder(change.abs()).iloc[-1])


def _size(signal_close: pd.Series) -> float:
    """Absolute weight from the closes up to and including the signal date."""
    atr = _atr(signal_close)
    if not atr > 0.0:
        return 0.0
    return RISK * float(signal_close.iloc[-1]) / (STOP_ATRS * atr)


def _entry_side(close: pd.Series) -> float:
    """+1 to go long, -1 to go short, 0 for no entry."""
    if not _adx(close) < ADX_MAX:
        return 0.0
    window = close.iloc[-BAND_WINDOW:]
    mean = float(window.mean())
    band = BAND_STDS * float(window.std(ddof=0))
    last = float(close.iloc[-1])
    if last > mean + band:
        return -1.0
    if last < mean - band:
        return 1.0
    return 0.0


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "USD_JPY"]
    rebalance = "D"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < MIN_HISTORY:
            return None

        targets: dict[str, float] = {}
        changed = False
        for pair in self.universe:
            close = prices[pair]
            held = ctx.holdings.get(pair, 0.0)
            targets[pair] = 0.0

            if held != 0.0:
                side = 1.0 if held > 0.0 else -1.0
                signal_close = close[close.index < ctx.entry_date[pair]]
                stop = ctx.entry_price[pair] - side * STOP_ATRS * _atr(signal_close)
                stopped = side * (float(close.iloc[-1]) - stop) <= 0.0
                expired = ctx.sessions_held(pair, prices) >= EXIT_AFTER
                if stopped or expired:
                    changed = True
                else:
                    targets[pair] = side * _size(signal_close)
            else:
                side = _entry_side(close)
                if side != 0.0:
                    targets[pair] = side * _size(close)
                    changed = True

        if not changed:
            return None

        gross = sum(abs(w) for w in targets.values())
        if gross > MAX_GROSS:
            targets = {pair: w * MAX_GROSS / gross for pair, w in targets.items()}
        return targets

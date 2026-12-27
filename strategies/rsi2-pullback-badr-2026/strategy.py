"""Two-day RSI pullback with the 200-day trend across futures.

Paper: Badr, K. (2026), "Do Profitable Backtests Survive? Evidence from 325
Futures Strategy Variants Across Ten Markets", Zenodo (working paper).
doi:10.5281/zenodo.25633414

Rules (meta.json "rules"):
1. Run at every daily close, separately for each of the eleven futures, using the
   back-adjusted front-contract series. A market is eligible once it has at least
   250 daily closes.
2. Trend filter: compare the latest close with the simple average of the last 200
   closes, including the latest one. Above means uptrend, below means downtrend.
3. Two-period RSI: take daily percentage changes, split them into gains and
   losses (both as non-negative numbers), and smooth each with Wilder's method
   with period 2 (seed with the simple mean of the first 2 changes in the
   available history, then new average = (previous average + current value) / 2).
   RSI = 100 * average gain / (average gain + average loss). If both averages are
   zero, RSI = 50.
4. Long entry: a market with no long position is bought when the close is above
   the 200-day average and RSI(2) is below 10.
5. Short entry: a market with no short position is sold short when the close is
   below the 200-day average and RSI(2) is above 90.
6. Exit a long when the close is above the simple average of the last 5 closes
   (including the latest). Exit a short when the close is below that 5-day
   average. There is no stop-loss, profit target or time limit, and a change of
   the 200-day trend alone does not close a position.
7. If a position's exit triggers on the same day that the opposite entry
   conditions are met, reverse directly into the opposite position.
8. Position size: the absolute weight is 0.04 divided by the market's annualised
   volatility (standard deviation of the last 60 daily returns up to the signal
   date, times the square root of 252), capped at 0.50. The size is fixed at
   entry and not re-estimated while the position is open.
9. Gross exposure: if the sum of absolute position sizes exceeds 2.0, multiply
   all weights by 2.0 divided by that sum. Markets without a position have weight
   0, and unused capital stays in cash.
10. On days with no new entry or exit in any market, make no change.

Implementation notes
* A market's current state is the sign of its holding in ctx.holdings.
* As rules 4 and 5 are worded, a market holding the opposite position also has
  "no long (short) position", so an opposite entry signal reverses it.
* The "available history" for the RSI is the price window passed in. With period 2
  the effect of the seed dies out almost at once.
* The volatility uses the sample standard deviation. ctx.entry_date is the fill
  date, one session after the signal, so a held position is sized from returns
  ending on the session before it. This keeps its size fixed while it is open.
* The gross cap is applied to the uncapped-gross sizes of all positions each time
  a new target vector is returned. When anything changes, the full vector is
  returned, including unchanged positions.
* A market with a missing latest close, or zero/NaN volatility, gets no new
  position. An existing position that cannot be evaluated or sized is kept as it
  is (None), and its current weight counts against the gross cap.
* All comparisons are strict.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MIN_HISTORY = 250
TREND_WINDOW = 200
EXIT_WINDOW = 5
RSI_PERIOD = 2
RSI_LONG = 10.0
RSI_SHORT = 90.0
VOL_WINDOW = 60
RISK_BUDGET = 0.04
MAX_WEIGHT = 0.50
MAX_GROSS = 2.0
ANNUAL_DAYS = 252


def _wilder_average(values: np.ndarray) -> float:
    """Wilder average: seeded with the mean of the first RSI_PERIOD values."""
    seeded = np.concatenate(([values[:RSI_PERIOD].mean()], values[RSI_PERIOD:]))
    smoothed = pd.Series(seeded).ewm(alpha=1.0 / RSI_PERIOD, adjust=False).mean()
    return float(smoothed.iloc[-1])


def _rsi(close: pd.Series) -> float:
    changes = close.pct_change().iloc[1:].to_numpy(dtype=float)
    gain = _wilder_average(np.maximum(changes, 0.0))
    loss = _wilder_average(np.maximum(-changes, 0.0))
    if gain + loss == 0.0:
        return 50.0
    return 100.0 * gain / (gain + loss)


def _size(close: pd.Series) -> float | None:
    """Absolute weight from the returns ending at the last row of ``close``."""
    returns = close.pct_change().iloc[1:]
    if len(returns) < VOL_WINDOW:
        return None
    vol = float(returns.iloc[-VOL_WINDOW:].std()) * math.sqrt(ANNUAL_DAYS)
    if not math.isfinite(vol) or vol <= 0.0:
        return None
    return min(RISK_BUDGET / vol, MAX_WEIGHT)


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "CL=F", "GC=F", "PL=F",
        "HG=F", "ZC=F", "ZS=F", "6E=F", "6J=F",
    ]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        sized: dict[str, float] = {}  # signed, before the gross cap
        flat: list[str] = []
        kept: list[str] = []          # open positions left untouched
        changed = False

        for ticker in self.universe:
            holding = ctx.holdings.get(ticker, 0.0)
            side = 1 if holding > 0.0 else (-1 if holding < 0.0 else 0)

            if not math.isfinite(float(prices[ticker].iloc[-1])):
                if side != 0:
                    kept.append(ticker)
                else:
                    flat.append(ticker)
                continue

            close = prices[ticker].dropna()
            last = float(close.iloc[-1])
            target = side

            # Exits (close against the 5-day average).
            if side != 0:
                exit_sma = float(close.iloc[-EXIT_WINDOW:].mean())
                if (side == 1 and last > exit_sma) or (side == -1 and last < exit_sma):
                    target = 0

            # Entries, including direct reversals.
            new_size = None
            if len(close) >= MIN_HISTORY:
                trend_sma = float(close.iloc[-TREND_WINDOW:].mean())
                rsi = _rsi(close)
                signal = 0
                if last > trend_sma and rsi < RSI_LONG:
                    signal = 1
                elif last < trend_sma and rsi > RSI_SHORT:
                    signal = -1
                if signal != 0 and signal != side:
                    new_size = _size(close)
                    if new_size is not None:
                        target = signal

            if target != side:
                changed = True

            if target == 0:
                flat.append(ticker)
            elif target != side:
                sized[ticker] = target * new_size
            else:
                # Held position: the size as of its signal date.
                entered = ctx.entry_date[ticker]
                held_size = _size(close[close.index < entered])
                if held_size is None:
                    kept.append(ticker)
                else:
                    sized[ticker] = side * held_size

        if not changed:
            return None

        kept_gross = sum(abs(ctx.holdings[t]) for t in kept)
        gross = sum(abs(w) for w in sized.values())
        scale = 1.0
        if gross > 0.0 and gross + kept_gross > MAX_GROSS:
            scale = max(MAX_GROSS - kept_gross, 0.0) / gross

        target_weights: dict[str, float | None] = {t: 0.0 for t in flat}
        target_weights.update({t: float(w * scale) for t, w in sized.items()})
        target_weights.update({t: None for t in kept})
        return target_weights

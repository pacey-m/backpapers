"""RSI mean reversion on major currency pairs.

Paper: Konovalova, M. E., Kuzmina, O. Yu., Lotoreva, N. N., Kshnyakina, M. S. and
Slesarenko, E. V. (2026), "Evaluating the Effectiveness of Speculative Strategies
Used by Retail Investors in the Forex Market", Economics and Innovation
Management, 66-75. doi:10.26730/2587-5574-2026-4-66-75

Rules (meta.json "rules"):
1. Universe: EUR_USD, GBP_USD, USD_JPY, USD_CHF, AUD_USD, USD_CAD and NZD_USD.
   A long position means long the first (base) currency of the pair.
2. Each weekday, for each pair, compute the 14-day Relative Strength Index from
   daily closes using Wilder's method. Take the daily close-to-close changes and
   split them into gains and losses (losses as positive numbers). Start the
   average gain and the average loss as the simple mean of the first 14 changes
   in the history window. Then update each as
   (previous average * 13 + current value) / 14.
   RSI = 100 - 100 / (1 + average gain / average loss). If the average loss is
   zero the RSI is 100; if both averages are zero it is 50.
3. Each pair's state is long, short or flat, taken from the position currently
   held. All pairs start flat.
4. Exit first: a long position is closed when RSI is 50 or higher; a short
   position is closed when RSI is 50 or lower.
5. Then entry: a pair that is flat (including one just closed) goes long if RSI
   is below 30 and short if RSI is above 70. Otherwise it stays flat.
6. A position that has not met its exit condition is kept. There is no stop-loss,
   profit target or time limit.
7. Each pair has a fixed slot: weight +1/7 when long, -1/7 when short, 0 when
   flat. Unused slots stay uninvested, so gross exposure is at most 1.
8. If no pair changes state on a day, return "no change". If any pair changes
   state, return the target weights of all seven pairs according to their states.

Implementation notes
* The RSI is computed over the whole window (lookback = 700 weekdays), so the
  choice of Wilder seed has no practical effect.
* Missing closes are dropped per pair before taking changes. A pair with fewer
  than 15 valid closes, or no price on the decision date, keeps its state.
* A pair's state is the sign of its held weight (ctx.holdings).
* A long can flip straight to a short (and the reverse) if the RSI jumps across
  both levels in one day.
* When any pair changes state, every open position is reset to its 1/7 slot.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RSI_LENGTH = 14
LOWER_LEVEL = 30.0
UPPER_LEVEL = 70.0
EXIT_LEVEL = 50.0
SLOT = 1.0 / 7.0


def wilder_average(values: np.ndarray) -> float:
    """Latest Wilder average, seeded with the simple mean of the first values."""
    seed = values[:RSI_LENGTH].mean()
    seeded = pd.Series(np.concatenate(([seed], values[RSI_LENGTH:])))
    return float(seeded.ewm(alpha=1.0 / RSI_LENGTH, adjust=False).mean().iloc[-1])


def wilder_rsi(closes: np.ndarray) -> float:
    """RSI of the latest close; needs at least RSI_LENGTH + 1 closes."""
    changes = np.diff(closes)
    avg_gain = wilder_average(np.maximum(changes, 0.0))
    avg_loss = wilder_average(np.maximum(-changes, 0.0))
    if avg_loss == 0.0:
        return 50.0 if avg_gain == 0.0 else 100.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


def next_state(state: int, rsi: float) -> int:
    """Apply the exit rule, then the entry rule (+1 long, -1 short, 0 flat)."""
    if state == 1 and rsi >= EXIT_LEVEL:
        state = 0
    elif state == -1 and rsi <= EXIT_LEVEL:
        state = 0
    if state == 0:
        if rsi < LOWER_LEVEL:
            return 1
        if rsi > UPPER_LEVEL:
            return -1
    return state


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "USD_JPY", "USD_CHF", "AUD_USD", "USD_CAD", "NZD_USD"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        states: dict[str, int] = {}
        changed = False
        for pair in self.universe:
            held = ctx.holdings.get(pair, 0.0)
            current = 1 if held > 0.0 else -1 if held < 0.0 else 0
            states[pair] = current

            closes = prices[pair].dropna()
            if len(closes) <= RSI_LENGTH or pd.isna(prices[pair].iloc[-1]):
                continue

            states[pair] = next_state(current, wilder_rsi(closes.to_numpy(dtype=float)))
            if states[pair] != current:
                changed = True

        if not changed:
            return None
        return {pair: float(state * SLOT) for pair, state in states.items()}

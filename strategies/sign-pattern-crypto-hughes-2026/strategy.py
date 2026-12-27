"""Three-day sign-pattern matching on large cryptocurrencies.

Paper: Hughes, T. B. (2026), "A sharp memory threshold for adapting to unknown
signal strength in predictable returns", Zenodo. doi:10.5281/zenodo.25626928

Rules (meta.json "rules"):
1. The rule is run every calendar day (UTC close) and treats each of the five
   coins separately, using only that coin's own prices.
2. Daily return r(d) = close(d) / close(d-1) - 1. The daily sign s(d) is +1 if
   r(d) > 0 and -1 if r(d) < 0. It is undefined if r(d) is exactly zero or a
   price is missing.
3. The word ending on day j is the ordered triple (s(j-2), s(j-1), s(j)). There
   are eight possible words.
4. Because orders fill at the next day's close, the outcome paired with the word
   ending on day j is s(j+2), the sign of the return from the close of day j+1
   to the close of day j+2.
5. On decision day t, build all pairs (word ending on j, s(j+2)) with j+2 <= t,
   using all history available to the function (at most the last 700 sessions).
   A pair counts only if all three signs of the word and the outcome sign are
   defined.
6. The score U is the sum of the outcome signs over the counted pairs whose word
   equals the word ending on day t.
7. The direction is +1 (long) if U > 0 and -1 (short) if U < 0. It is 0 if U = 0,
   if the word ending on day t has an undefined sign, or if the coin has fewer
   than 40 counted pairs across all words.
8. Volatility sigma is the sample standard deviation of the coin's last 30 daily
   returns ending on day t, multiplied by the square root of 365. The weight is
   0 if 30 returns are not available or sigma is zero.
9. Target weight of each coin = direction x 0.20 x min(1, 0.50 / sigma). Gross
   exposure is therefore at most 100% of NAV. Unused capital stays in cash, and
   the weight of an inactive coin is not redistributed.
10. New target weights are set every day.

Implementation notes
* lookback = 700 rows, the history cap of rule 5. The window holds 700 closes,
  hence 699 daily returns.
* The engine starts a backtest only once every coin can fill the lookback. The
  backtest therefore starts later than 2018 (about 700 days after the youngest
  coin's first price). The extraction note asked for no longer warm-up, but a
  shorter lookback would cap the pattern history and break rule 5.
* Missing prices are not forward-filled: both adjacent returns are undefined.
* A zero return has no sign, but it still counts as a return in the volatility.
* A full weight vector is returned every day (0 for inactive coins).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MAX_HISTORY = 700
MIN_PAIRS = 40
VOL_WINDOW = 30
DAYS_PER_YEAR = 365
TARGET_VOL = 0.50
SLICE = 0.20


def _direction(returns: np.ndarray) -> int:
    """+1, -1 or 0 from the outcomes that followed the latest three-day word."""
    # A pair needs a three-day word, a skipped day and the outcome day.
    if len(returns) < 5:
        return 0
    defined = np.isfinite(returns) & (returns != 0.0)
    up = (returns > 0.0).astype(int)

    # Element k describes the word ending on return k + 2.
    words = 4 * up[:-2] + 2 * up[1:-1] + up[2:]
    word_ok = defined[:-2] & defined[1:-1] & defined[2:]
    if not word_ok[-1]:
        return 0

    # Pair the word ending on j with the sign on j + 2 (j + 2 <= t).
    past_words = words[:-2]
    outcomes = returns[4:]
    counted = word_ok[:-2] & defined[4:]
    if int(counted.sum()) < MIN_PAIRS:
        return 0

    matches = counted & (past_words == words[-1])
    score = float(np.sign(outcomes[matches]).sum())
    if score > 0.0:
        return 1
    if score < 0.0:
        return -1
    return 0


def _volatility(returns: np.ndarray) -> float:
    """Annualised volatility of the last 30 returns; 0 if not available."""
    recent = returns[-VOL_WINDOW:]
    if len(recent) < VOL_WINDOW or not np.isfinite(recent).all():
        return 0.0
    return float(np.std(recent, ddof=1)) * math.sqrt(DAYS_PER_YEAR)


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD", "XRP-USD", "BCH-USD"]
    rebalance = "D"
    lookback = MAX_HISTORY

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target: dict[str, float] = {}
        for ticker in self.universe:
            close = prices[ticker].to_numpy(dtype=float)
            returns = close[1:] / close[:-1] - 1.0

            direction = _direction(returns)
            sigma = _volatility(returns)
            if direction == 0 or sigma <= 0.0:
                target[ticker] = 0.0
            else:
                target[ticker] = float(direction * SLICE * min(1.0, TARGET_VOL / sigma))
        return target

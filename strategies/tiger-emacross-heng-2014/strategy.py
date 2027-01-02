"""20/100-day EMA crossover on Southeast Asian "Tiger Cub" equity markets.

Paper: Heng, P. and Niblock, S. J. (2014), "Trading with Tigers: A Technical
Analysis of Southeast Asian Stock Index Futures", International Economic
Journal 28(4), 679-692. doi:10.1080/10168737.2014.928895

Rules (meta.json "rules"):
1. Trade four markets, each with its own signal and an equal 25% slice of NAV:
   Indonesia (signal ^JKSE, traded EIDO), Malaysia (signal ^KLSE, traded EWM),
   Philippines (signal and traded EPHE) and Thailand (signal and traded THD).
   The index tickers ^JKSE and ^KLSE always have weight 0.
2. For each signal series, compute a 20-day and a 100-day exponential moving
   average of its daily closes, using only days on which the series has a price:
   EMA_t = (2/n) * P_t + (1 - 2/n) * EMA_(t-1). The smoothing factor is 2/n, not
   2/(n+1). Each recursion starts with the simple average of the first n
   available closes.
3. A market is long (+25% in its ETF) while the 20-day EMA of its signal series
   is above the 100-day EMA, and short (-25%) while it is below. The position is
   taken as soon as both averages exist. An exact tie keeps the previous
   position.
4. Check the signals every session using closes up to and including that day,
   and trade at the next session's close. Send new target weights only when at
   least one market's position changes, setting all four slices to their current
   targets. Otherwise make no change.
5. A market's slice is held in cash until its signal series has 100 closes, or if
   it has no new close within the last 10 sessions.

Implementation notes
* expanding = True: both averages are recomputed from the whole history on every
  decision, so no state is kept between calls.
* A signal is stale when its last close is more than 10 rows before the decision
  date.
* A tie on the very first comparison gives no position until the averages first
  differ.
* A position "changes" when the sign of a market's target differs from the sign
  of what is held (ctx.holdings). This also sends the first positions.
* An ETF with no price on the decision date has a target of 0.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# (signal series, traded ETF)
MARKETS = (("^JKSE", "EIDO"), ("^KLSE", "EWM"), ("EPHE", "EPHE"), ("THD", "THD"))
SIGNAL_ONLY = ("^JKSE", "^KLSE")
FAST = 20
SLOW = 100
MAX_STALE = 10
SLICE = 0.25


def _ema(closes: np.ndarray, n: int) -> np.ndarray:
    """EMA with smoothing 2/n, seeded at close n with the mean of the first n."""
    seeded = closes[n - 1:].copy()
    seeded[0] = closes[:n].mean()
    return pd.Series(seeded).ewm(alpha=2.0 / n, adjust=False).mean().to_numpy()


def _side(signal: pd.Series) -> float:
    """+1 long, -1 short, 0 cash, from the signal's closes up to the decision date."""
    values = signal.to_numpy(dtype=float)
    valid = np.flatnonzero(np.isfinite(values))
    if valid.size < SLOW or len(values) - 1 - valid[-1] > MAX_STALE:
        return 0.0
    closes = values[valid]
    # Both averages from the 100th close onward.
    gap = _ema(closes, FAST)[SLOW - FAST:] - _ema(closes, SLOW)
    decided = gap[gap != 0.0]  # a tie keeps the previous position
    return float(np.sign(decided[-1])) if decided.size else 0.0


class Strategy(BaseStrategy):
    universe = ["EIDO", "EWM", "EPHE", "THD", "^JKSE", "^KLSE"]
    rebalance = "D"
    lookback = 130  # 100 signal closes, with room for local holidays
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        today = prices.iloc[-1]
        targets = {
            etf: SLICE * _side(prices[signal]) if np.isfinite(today[etf]) else 0.0
            for signal, etf in MARKETS
        }
        changed = any(
            np.sign(target) != np.sign(ctx.holdings.get(etf, 0.0))
            for etf, target in targets.items()
        )
        if not changed:
            return None
        return {**targets, **{ticker: 0.0 for ticker in SIGNAL_ONLY}}

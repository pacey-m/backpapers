"""Same-half-hour return continuation in sector ETFs (last half hour only).

Paper: Murphy, D. and Thirumalai, R. S. (2017), "Short-Term Return
Predictability and Repetitive Institutional Net Order Activity", Journal of
Financial Research. doi:10.1111/jfir.12131

Rules (meta.json "rules"):
1. Use 30-minute regular-hours bars. For each ETF and each past full session,
   the last-half-hour return is the close of the 15:30-16:00 bar divided by the
   close of the 15:00-15:30 bar, minus 1.
2. Each full session, decide at 15:29 New York time (the order fills at 15:30).
   The signal for each ETF is the simple average of its last-half-hour returns
   over the previous 20 full sessions. The current day is not included.
3. Rank the nine ETFs by the signal. Go long the top 3 with a weight of +1/3
   each and short the bottom 3 with a weight of -1/3 each (gross exposure 2,
   net 0). The middle 3 have zero weight. Break ties by ticker in alphabetical
   order.
4. Decide again at one minute before the close (the order fills at the close)
   and set all weights to zero. No positions are held overnight or during any
   other part of the day.
5. On shortened sessions (early close), do not trade. Shortened sessions are
   also excluded from the 20-session signal window.
6. Do not trade until 20 full past sessions are available. If an ETF lacks a
   needed bar in a session, average over its available observations, and leave
   it out of the ranking if it has fewer than 15.

Implementation notes
* A full session is one with a bar ending at 16:00. At 15:29 today's 16:00 bar
  does not exist yet, so only prior sessions enter the signal.
* The engine skips the 15:29 decision on early-close days. The "close-1"
  decision returns all-zero weights, which trades nothing on those days because
  the book is already flat.
* Ranking is one ordering by (signal descending, ticker ascending): the first
  three are long and the last three are short.
* If fewer than six ETFs are eligible, the long and short legs cannot both be
  filled without overlapping, so nothing is held.
* lookback = 320 bars holds more than 20 full sessions (13 bars each), even
  with today's bars and a few shortened sessions in the window.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL_SESSIONS = 20
MIN_OBSERVATIONS = 15
LEG_SIZE = 3
LEG_WEIGHT = 1.0 / 3.0
ENTRY_MINUTE = 15 * 60 + 29
START_BAR_MINUTE = 15 * 60 + 30
END_BAR_MINUTE = 16 * 60


class Strategy(BaseStrategy):
    universe = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
    rebalance = "I"
    decision_times = ["15:29", "close-1"]
    bar = "30Min"
    fields = ["close"]
    lookback = 320

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # Every decision other than the 15:29 entry leaves the book flat.
        if ctx.time.hour * 60 + ctx.time.minute != ENTRY_MINUTE:
            return {}

        minute = prices.index.hour * 60 + prices.index.minute
        end = prices.loc[minute == END_BAR_MINUTE]
        start = prices.loc[minute == START_BAR_MINUTE]
        full_days = end.index.normalize()
        end = end.set_axis(full_days, axis=0)
        start = start.set_axis(start.index.normalize(), axis=0).reindex(full_days)

        returns = (end / start - 1.0).iloc[-SIGNAL_SESSIONS:]
        if len(returns) < SIGNAL_SESSIONS:
            return {}

        counts = returns.count()
        signal = returns.mean()
        eligible = [t for t in self.universe if counts[t] >= MIN_OBSERVATIONS]
        if len(eligible) < 2 * LEG_SIZE:
            return {}

        ranked = sorted(eligible, key=lambda t: (-float(signal[t]), t))
        target = {t: LEG_WEIGHT for t in ranked[:LEG_SIZE]}
        target.update({t: -LEG_WEIGHT for t in ranked[-LEG_SIZE:]})
        return target

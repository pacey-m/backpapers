"""30-week average breakouts in 3X ETFs with a 5-day average exit.

Paper: 韩英善 (2026), "FHAT Technical Note 066: Impulse Duration and Post-Peak
Drawdowns After Weekly Moving-Average Breakouts in 3X ETFs", Zenodo.
doi:10.5281/zenodo.24036762

Rules (meta.json "rules"):
1. Six ETFs are followed independently: SOXL, SOXS, TQQQ, SQQQ, UPRO and SPXU.
   Positions are long only, including in the inverse funds (our choice).
2. Each session, compute each ETF's dynamic 30-week moving average: the simple
   mean of today's close (standing for the current week) and the weekly closes
   of the 29 preceding calendar weeks. A weekly close is the close on the last
   session of that week.
3. Entry: an ETF without a position is bought when today's close is above
   today's 30-week average and yesterday's close was at or below the 30-week
   average as computed yesterday. The paper uses this kind of breakout as the
   start of its measurements; buying on it, and this exact definition of the
   first day above, are our choices.
4. Exit: a held ETF is sold at the first daily close, after the breakout day,
   that is below its 5-day simple moving average (the mean of the last five
   daily closes, today included). The paper uses this event to mark the end of
   the impulse; selling on it is our choice. There is no fixed holding period,
   stop-loss or profit target. A later position needs a new breakout.
5. Each held ETF gets a weight of 1/6 of NAV and each unheld slice stays in
   cash (our choice). Decisions use the close and trade at the next session's
   close. On days with no entry or exit the function returns no change. The
   strategy is expected to be out of any given ETF most of the time.

Implementation notes
* Each ETF's held/flat state is rebuilt from the price window on every call:
  walking forward, a flat ETF becomes held on a breakout and a held ETF becomes
  flat on the first later close below its 5-day mean. The exit therefore also
  applies on the fill day, and a signal is not lost while its order is pending.
  An ETF cannot exit and re-enter on the same day.
* An order is sent only when the set of ETFs that should be held differs from
  the set in ctx.holdings. With next-session execution this happens on entry
  and exit days, and on the first decision if any ETF should already be held.
* On such a day every held ETF is set to 1/6, so positions that have drifted
  are reset to that weight. On all other days they are left to drift.
* Weeks run Monday to Sunday. No signal is given until 29 earlier weeks are in
  the window.
* The exit is checked on daily closes only.
* lookback = 400 sessions: about 145 for the 29 earlier weeks and the rest for
  rebuilding the positions.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

PRIOR_WEEKS = 29
EXIT_DAYS = 5
SLICE = 1.0 / 6.0


class Strategy(BaseStrategy):
    universe = ["SOXL", "SOXS", "TQQQ", "SQQQ", "UPRO", "SPXU"]
    rebalance = "D"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        weeks = prices.index.to_period("W")
        weekly = prices.groupby(weeks).last()
        # For each week, the sum of the weekly closes of the 29 weeks before it.
        prior_sum = weekly.shift(1).rolling(PRIOR_WEEKS).sum().reindex(weeks)
        prior_sum.index = prices.index
        average = (prices + prior_sum) / (PRIOR_WEEKS + 1)

        entries = (prices > average) & (prices.shift(1) <= average.shift(1))
        exits = prices < prices.rolling(EXIT_DAYS).mean()

        target = set()
        for ticker in self.universe:
            held = False
            for entry, leave in zip(entries[ticker].to_numpy(), exits[ticker].to_numpy()):
                if held:
                    held = not leave
                else:
                    held = bool(entry)
            if held:
                target.add(ticker)

        if target == set(ctx.holdings):
            return None
        return {t: (SLICE if t in target else 0.0) for t in self.universe}

"""January effect in selected national stock markets.

Paper: Eduah, N., Debrah, G., Aidoo, E. K. and Mettle, F. O. (2024), "Comparative
analysis of stochastic seasonality, January effect and market efficiency between
emerging and industrialized markets", Heliyon 10(7), e28301.
doi:10.1016/j.heliyon.2024.e28301

Rules (meta.json "rules"):
1. Universe: the markets where the paper's January regression gives a positive
   coefficient significant at the 5% level, each through one country ETF: Brazil
   (EWZ), Ireland (EIRL), South Africa (EZA), Turkey (TUR), Denmark (EDEN) and
   Italy (EWI). Portugal also qualifies but is left out for lack of an ETF. The
   other 13 markets of the paper are not traded. The list is fixed and is never
   re-tested or changed.
2. The only signal is the calendar month: each of the six ETFs is held long
   during January and at no other time. No price information, filter or stop is
   used, and there are no short positions.
3. Entry: the check runs daily. On the second-to-last session of December, set
   the target weights, so that the trade fills at the close of the last December
   session and the whole January return is earned. The last session of December
   is the last weekday on or before 31 December.
4. Weights: 1/6 of NAV in each of the six ETFs, 100% invested in total (our
   choice). Weights are not rebalanced during January: return 'no change' on all
   other January sessions.
5. Exit: on the second-to-last session of January (the weekday before the last
   weekday of January), set all weights to zero, so that the trade fills at the
   last January close. The portfolio is then entirely in cash, earning nothing,
   until the next December entry. It is out of the market about eleven months in
   twelve.

Implementation notes
* The second-to-last session of a month is the one with
  ctx.sessions_left_in_month == 1 on the NYSE calendar.
* Every day other than the December entry and the January exit returns None
  ("no change").
* Entry happens only on the December entry day, as the rules state. There is no
  catch-up entry for a run that first starts part-way through January.
* Each ETF always gets 1/6. The engine only calls the strategy with priced
  instruments, so no reweighting for missing prices is needed.
* No prices are used, so lookback is minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ENTRY_MONTH = 12
EXIT_MONTH = 1
SESSIONS_LEFT_ON_TRADE_DAY = 1


class Strategy(BaseStrategy):
    universe = ["EWZ", "EIRL", "EZA", "TUR", "EDEN", "EWI"]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.sessions_left_in_month != SESSIONS_LEFT_ON_TRADE_DAY:
            return None
        if ctx.date.month == ENTRY_MONTH:
            slice_weight = 1.0 / len(self.universe)
            return {ticker: slice_weight for ticker in self.universe}
        if ctx.date.month == EXIT_MONTH:
            return {ticker: 0.0 for ticker in self.universe}
        return None

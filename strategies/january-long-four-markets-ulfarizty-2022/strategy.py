"""January-only long in US, German, Japanese and Indonesian equity ETFs.

Paper: Ulfarizty, Z. P. and Komariah, S. (2022), "Januari efek di Bursa Efek
Indonesia, Bursa Efek Amerika, Bursa Efek Jerman, dan Bursa Efek Jepang
sebelum, sesaat dan sesudah pandemi Covid-19", Fair Value Jurnal Ilmiah
Akuntansi dan Keuangan 5(4), 1819-1829. doi:10.32670/fairvalue.v5i4.2617

Rules (meta.json "rules"):
1. Universe: DIA, EWG, EWJ, EIDO, with equal weights of 25% each while invested.
2. Decide at each month-end (last NYSE session of the month); trades fill at
   the next session's close.
3. At the last session of December, set the target to 25% in each of the four
   ETFs.
4. At the last session of January, set all weights to 0 (cash). At every other
   month-end keep all weights at 0.
5. The strategy holds the basket from the December month-end close, through
   January, to the January month-end close, and is in cash about 11 months
   of 12.
6. No leverage, no shorts, cash earns nothing.

Implementation notes
* Rule 5 is worded awkwardly; it is read (as the extraction notes say) as a
  restatement of rules 3-4: the basket is bought at the December month-end
  decision and sold at the January month-end decision.
* The basket is bought only when the decision date is December AND the last
  session of the month (ctx.is_month_end). The engine's forced first decision
  (two sessions before 2018-01-01) falls in late December but is not the last
  session, so it returns cash; the December 2017 month-end decision a few
  sessions later then buys the basket as rule 3 says.
* At every other decision all weights are 0. Returning 0 when already flat
  trades nothing.
* The rule uses only the calendar, so lookback is kept small.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WEIGHT = 0.25
ENTRY_MONTH = 12


class Strategy(BaseStrategy):
    universe = ["DIA", "EWG", "EWJ", "EIDO"]
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        invest = ctx.is_month_end and ctx.date.month == ENTRY_MONTH
        w = WEIGHT if invest else 0.0
        return {t: float(w) for t in self.universe}

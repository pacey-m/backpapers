"""January-only holding in five international equity markets.

Paper: Enow, S. T. (2024), "Revisiting the January effect anomaly: evidence
from international stock markets", International Journal of Research in
Business and Social Science 13(4), 245-251. doi:10.20525/ijrbs.v13i4.3273

Rules (meta.json "rules"):
1. Universe: EWJ, EZA, EWQ, EWG, QQQ, each with an equal target weight of 20%
   of NAV when invested.
2. Rebalance on the last NYSE session of each month. Trades execute at the
   next session's close.
3. At the last session of December, set the target weight of each ETF to +20%
   (total 100% long).
4. At the last session of January, set all weights to 0 (cash).
5. At every other month-end, return the current weights unchanged: invested
   positions stay invested between the December and January month-ends, and
   everything else stays in cash.
6. No shorting and no leverage. Cash earns nothing. The strategy is invested
   roughly one month in twelve.

Implementation notes
* The month is taken from the decision date ``ctx.date``.
* "Return the current weights unchanged" is implemented as ``None`` (no
  trade), so positions are neither traded nor rebalanced.
* The engine's one forced initial decision is not a month-end. Rules 3 and 4
  apply only at the last session of the month, so on any decision that is not
  a month-end the strategy returns ``None`` (it starts in cash). The real
  December month-end that follows then opens the position as usual.
* Prices are not needed; lookback is kept minimal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKERS = ["EWJ", "EZA", "EWQ", "EWG", "QQQ"]
WEIGHT = 0.20
ENTRY_MONTH = 12  # December month-end: buy
EXIT_MONTH = 1    # January month-end: go to cash


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "M"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if not ctx.is_month_end:
            return None
        month = ctx.date.month
        if month == ENTRY_MONTH:
            return {t: WEIGHT for t in TICKERS}
        if month == EXIT_MONTH:
            return {t: 0.0 for t in TICKERS}
        return None

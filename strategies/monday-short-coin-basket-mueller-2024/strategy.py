"""Short the crypto basket on Mondays.

Paper: Mueller, L. (2024), "Revisiting seasonality in cryptocurrencies",
Finance Research Letters. doi:10.1016/j.frl.2024.105429

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, XRP-USD, LTC-USD, BCH-USD, ADA-USD, XLM-USD,
   EOS-USD, TRX-USD, XMR-USD, DASH-USD, ETC-USD. Rebalance daily on the 24/7
   UTC calendar.
2. On each decision date that is a Sunday (UTC), set the target weight of each
   coin to -1/12 (gross exposure 1, net short). With the engine's execution
   timing, this position earns the Monday close-to-close return.
3. On every other decision date (Monday through Saturday), set all weights to
   0 (flat). Cash earns nothing.
4. No signal, lookback or filter is used; the rule is purely calendar-based.
   The strategy is short about 1/7 of the time.

Implementation notes
* "Sunday" is read from the decision date itself (ctx.date.day_of_week == 6,
  a UTC calendar day on the crypto calendar), which is the same day that
  ctx.is_week_end flags for crypto.
* The code follows rule 2 literally: the short target is set on the Sunday
  decision and the flat target on every other decision. Which day's return
  the position actually earns depends on the engine's EXEC_LAG; the rules'
  statement that it earns Monday's return is taken from the meta and is not
  enforced or adjusted here.
* Every decision returns a full set of weights (-1/12 or 0). Re-sending an
  unchanged flat target does not trade, so it costs nothing.
* No signal uses prices, so lookback is 1 (the minimum).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

COINS = [
    "BTC-USD",
    "ETH-USD",
    "XRP-USD",
    "LTC-USD",
    "BCH-USD",
    "ADA-USD",
    "XLM-USD",
    "EOS-USD",
    "TRX-USD",
    "XMR-USD",
    "DASH-USD",
    "ETC-USD",
]
SUNDAY = 6
SHORT_WEIGHT = -1.0 / len(COINS)


class Strategy(BaseStrategy):
    universe = COINS
    rebalance = "D"
    lookback = 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        is_sunday = pd.Timestamp(ctx.date).day_of_week == SUNDAY
        w = SHORT_WEIGHT if is_sunday else 0.0
        return {t: float(w) for t in self.universe}

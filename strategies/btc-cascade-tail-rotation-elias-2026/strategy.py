"""Bitcoin-gated rotation down the crypto cascade.

Paper: Elias-Eliashberg Elias, M. and Elias Eliashberg Elias, M. E. (2026),
"Timing the Window: A gated regime engine for issuance and rotation in
crypto-asset markets", Zenodo. doi:10.5281/zenodo.24284380
(implemented from the abstract only; see meta.json "replication").

Rules (meta.json "rules"):
1. The calendar is crypto daily (UTC days, 365 per year). The strategy is
   evaluated every day on the daily closes.
2. Regime signal on BTC-USD only: compute the 50-day simple moving average of
   the daily closes (the current close and the 49 before it), and the 20-day
   return (today's close divided by the close 20 days earlier, minus 1).
3. Expansion holds when BTC's close is above its 50-day SMA AND its 20-day
   return is positive. Otherwise the regime is contraction.
4. On a day when the regime switches from contraction to expansion (and on the
   first decision date if the regime is expansion), set weights of 1/8 (12.5%
   of NAV) in each of ETH-USD, XRP-USD, LTC-USD, ADA-USD, XLM-USD, DOGE-USD,
   ETC-USD and TRX-USD. BTC-USD weight is always 0.
5. On a day when the regime switches from expansion to contraction, set all
   weights to 0 (all cash, earning nothing).
6. While in expansion, also reset the basket to equal 1/8 weights on the last
   day of each calendar month. On all other days, return no change. There is
   no leverage and no shorting.

Implementation notes
* No state is kept between calls: yesterday's (and the day before's) regime is
  recomputed from the price window, so lookback = 52 days (50 closes for the SMA
  at t-2, plus two more days).
* "First decision date" cannot be read from the window, so it is recognised as:
  regime is expansion, nothing is held, and the regime did not switch to
  expansion yesterday. The last condition excludes the day after a switch, when
  the entry order is still pending (it executes one session later, so
  ctx.holdings is still empty). Apart from the first decision, an empty book in
  expansion only occurs in that pending case, so this adds no extra trades.
* If the window is too short to compute the regime two days back, the
  "switched yesterday" check counts as False.
* Month-end is ctx.is_month_end (crypto: the last UTC day of the month).
* The engine never passes missing prices, so the basket is always 1/8 each;
  the extraction note about re-splitting a missing coin's weight is not needed.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "BTC-USD"
BASKET = ["ETH-USD", "XRP-USD", "LTC-USD", "ADA-USD", "XLM-USD",
          "DOGE-USD", "ETC-USD", "TRX-USD"]
SMA_DAYS = 50
RET_DAYS = 20
BASKET_WEIGHT = 1.0 / len(BASKET)


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "ADA-USD",
                "XLM-USD", "DOGE-USD", "ETC-USD", "TRX-USD"]
    rebalance = "D"
    lookback = 52

    @staticmethod
    def _regime(btc: pd.Series) -> pd.Series:
        """1.0 = expansion, 0.0 = contraction, NaN = not enough history."""
        sma = btc.rolling(SMA_DAYS, min_periods=SMA_DAYS).mean()
        ret = btc / btc.shift(RET_DAYS) - 1.0
        expansion = ((btc > sma) & (ret > 0.0)).astype(float)
        return expansion.where(sma.notna() & ret.notna())

    def _basket(self) -> dict[str, float]:
        out = {t: BASKET_WEIGHT for t in BASKET}
        out[SIGNAL] = 0.0
        return out

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        regime = self._regime(prices[SIGNAL])
        today = regime.iloc[-1]
        yesterday = regime.iloc[-2] if len(regime) >= 2 else float("nan")
        before = regime.iloc[-3] if len(regime) >= 3 else float("nan")
        if pd.isna(today):
            return None
        expansion = today == 1.0

        if not expansion:
            if yesterday == 1.0:  # switch expansion -> contraction
                return {t: 0.0 for t in self.universe}
            return None

        switched_today = yesterday == 0.0
        switched_yesterday = yesterday == 1.0 and before == 0.0
        held = any(abs(w) > 0.0 for w in ctx.holdings.values())

        if switched_today:
            return self._basket()
        if not held and not switched_yesterday:  # first decision in expansion
            return self._basket()
        if ctx.is_month_end:
            return self._basket()
        return None

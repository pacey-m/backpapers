"""Bitcoin hourly lead-lag into Ethereum and Litecoin.

Paper: Yousaf, I. and Ali, S. (2020), "The COVID-19 outbreak and high frequency
information transmission between major cryptocurrencies: Evidence from the
VAR-DCC-GARCH approach", Borsa Istanbul Review. doi:10.1016/j.bir.2020.10.003
(The paper defines no trading rule. The lead-lag rule below is our own
derivation from its spillover findings.)

Rules (meta.json "rules"):
1. Decision times: every hour on the hour, UTC (00:00 via 'close' of the
   previous day, then 01:00, ..., 23:00), using 60-minute bars.
2. At each decision time compute BTC-USD's return over the last completed
   60-minute bar (close at the decision time divided by the close one hour
   earlier, minus 1).
3. If that return is greater than 0, set the weight of ETH-USD to +0.5 and of
   LTC-USD to +0.5. If it is less than 0, set ETH-USD to -0.5 and LTC-USD to
   -0.5. If it is exactly 0, hold the current positions unchanged.
4. The BTC-USD weight is always 0. Gross exposure is 1.0. Positions are held
   until the next hourly decision, and orders fill one minute after the
   decision as the engine does.
5. The strategy is long or short ETH and LTC 100% of the time, so it is never
   flat.

Implementation notes
* decision_times = "01:00" ... "23:00" plus "close" (24:00 UTC, i.e. the 00:00
  decision). Bars are indexed by their end time, so at each decision the last
  bar is the one ending at the decision time and the bar before it ends one
  hour earlier (at 01:00 that is the previous day's last bar, ending 24:00).
* The BTC return is last close / previous close - 1. If either close is
  missing (NaN, non-positive) or the two bars are not exactly one hour apart
  (a data gap), the positions are kept unchanged, as for a zero return
  (extraction note: "if data are missing, keep the previous weights").
* Ambiguity: when the signal points the same way as the positions already held
  (both ETH and LTC already long for a positive return, or both short for a
  negative one), we return None and keep the positions without re-trading them
  back to exactly 0.5 each, so drift is not rebalanced every hour (the engine
  charges costs on every trade). A trade is sent only when the direction
  changes or the positions differ in sign from the target (e.g. the first
  decision, when nothing is held).
* The very first decision with a zero/missing signal leaves the portfolio flat
  until the first non-zero BTC return; after that it is never flat.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SIGNAL = "BTC-USD"
TRADED = ["ETH-USD", "LTC-USD"]
LEG_WEIGHT = 0.5
BAR = pd.Timedelta(hours=1)


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "I"
    decision_times = [f"{h:02d}:00" for h in range(1, 24)] + ["close"]
    bar = "60Min"
    fields = ["close"]
    lookback = 4

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        btc = prices[SIGNAL]
        if len(btc) < 2:
            return None
        if prices.index[-1] - prices.index[-2] != BAR:
            return None
        last = float(btc.iloc[-1])
        prev = float(btc.iloc[-2])
        if not (last == last and prev == prev) or prev <= 0.0 or last <= 0.0:
            return None

        ret = last / prev - 1.0
        if ret > 0.0:
            sign = 1.0
        elif ret < 0.0:
            sign = -1.0
        else:
            return None

        already = all(ctx.holdings.get(t, 0.0) * sign > 0.0 for t in TRADED)
        if already and ctx.holdings.get(SIGNAL, 0.0) == 0.0:
            return None

        target = {t: sign * LEG_WEIGHT for t in TRADED}
        target[SIGNAL] = 0.0
        return target

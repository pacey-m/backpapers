"""Weekly commodity futures basis-momentum spread.

Paper: Chi, Y., El-Jahel, L. and Vu, T. (2026), "News Sentiment and Commodity
Futures Investing", Journal of Futures Markets. doi:10.2139/ssrn.7827262

Rules (meta.json "rules"):
1. Universe: 20 commodity futures (WTI crude, Brent crude, natural gas, RBOB
   gasoline, heating oil, gold, silver, copper, platinum, palladium, corn,
   soybeans, Chicago wheat, soybean oil, feeder cattle, lean hogs, coffee, sugar,
   cocoa, cotton). For each, the front contract is traded, and the next contract
   is used only for the signal and always has zero weight.
2. On the last session of each week, take each market's last close of every week
   for both the front and the next contract series, and compute weekly returns
   from one week-end close to the next.
3. Basis-momentum of a market is the compounded return of the front contract over
   the latest 52 weekly returns minus the compounded return of the next contract
   over the same 52 weeks. The 52-week window, matching the usual 12-month
   definition, and the formula are our choice based on the Boons and Prado factor
   that the paper cites.
4. Rank only markets that have all 52 weekly returns for both contracts and a
   price in the current week. If fewer than 8 markets qualify, hold nothing (our
   choice).
5. Sort the qualifying markets by basis-momentum into quartiles. With n
   qualifying markets, the top group is the k = floor(n/4) highest values and the
   bottom group is the k lowest (the rounding is our choice).
6. Go long the top group and short the bottom group, equal-weighted within each:
   +1/k of NAV per long and -1/k per short, so each side has 100% notional and
   gross exposure is 200% (equal weights are our choice). All other markets have
   zero weight.
7. The signal is set at the week's last close (normally Friday), the trade is
   made at the next session's close (normally Monday), and positions are held for
   one week until the next rebalance.

Implementation notes
* Weeks end on Friday. A week's close is the last available close in that week,
  so a holiday Friday uses the prior session. A week with no close for a contract
  is not forward-filled, and the market is then left out.
* 52 weekly returns need 53 week-end closes for each of the two contracts. A
  close that is zero or negative gives no meaningful return, so it counts as
  missing.
* The current week's close is the decision date's week so far. On the engine's
  forced first decision, which need not be a week-end, the latest close stands in.
* Equal basis-momentum values are ordered by ticker.
* lookback = 280 sessions always contains the 53 week-end closes.
* The execution lag and the holding period (rule 7) are handled by the engine.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

ROOTS = (
    "CL", "BZ", "NG", "RB", "HO",
    "GC", "SI", "HG", "PL", "PA",
    "ZC", "ZS", "ZW", "ZL",
    "GF", "HE",
    "KT", "YO", "CJ", "TT",
)
WEEKS = 52
MIN_MARKETS = 8
GROUPS = 4


class Strategy(BaseStrategy):
    universe = [f"{root}=F" for root in ROOTS] + [f"{root}2=F" for root in ROOTS]
    rebalance = "W"
    lookback = 280

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        weekly = prices.groupby(prices.index.to_period("W-FRI")).last()
        if len(weekly) < WEEKS + 1:
            return target

        window = weekly.iloc[-(WEEKS + 1):]
        returns = (window / window.shift(1) - 1.0).iloc[1:]
        compounded = (1.0 + returns).prod() - 1.0
        complete = (window > 0.0).all()  # False for a missing close as well

        signal: dict[str, float] = {}
        for root in ROOTS:
            front, second = f"{root}=F", f"{root}2=F"
            if complete[front] and complete[second]:
                signal[front] = float(compounded[front] - compounded[second])
        if len(signal) < MIN_MARKETS:
            return target

        ranked = sorted(signal, key=lambda ticker: (-signal[ticker], ticker))
        k = len(ranked) // GROUPS
        for ticker in ranked[:k]:
            target[ticker] = 1.0 / k
        for ticker in ranked[-k:]:
            target[ticker] = -1.0 / k
        return target

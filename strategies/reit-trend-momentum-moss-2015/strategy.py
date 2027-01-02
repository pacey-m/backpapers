"""Country REIT momentum with a trend filter.

Paper: Moss, A., Clare, A., Thomas, S. and Seaton, J. (2015), "Trend Following
and Momentum Strategies for Global REITs", Journal of Real Estate Portfolio
Management 21(1), 21-31. doi:10.1080/10835547.2015.12089969

Rules (meta.json "rules"):
1. The ranked universe is one fund per country for the paper's 15 markets: VNQ
   (United States), EWA (Australia), EWK (Belgium), EWC (Canada), EWQ (France),
   EWG (Germany), EWH (Hong Kong), EWI (Italy), EWJ (Japan), EWN (Netherlands),
   ENOR (Norway), EWS (Singapore), EWD (Sweden), EWL (Switzerland) and EWU
   (United Kingdom).
2. Decide once a month, on the last session of the month, using month-end
   adjusted closes. Trades execute at the next session's close and the positions
   are held until the next monthly rebalance.
3. For each of the 15 funds compute the score R / V. R is the 12-month total
   return, the latest month-end close divided by the month-end close 12 months
   earlier, minus 1. V is the realised volatility over the same period, taken as
   the sample standard deviation of the 12 monthly returns (our choice). A fund
   needs 13 month-end closes to be ranked.
4. Rank all ranked funds by score, highest first, and select the top 3. Each
   selected fund has a slot of one third of NAV. The ranking is done on all
   funds, before any trend filter.
5. For each selected fund compute the simple average of its last 10 month-end
   closes, including the current one. The fund is in an uptrend if the current
   month-end close is strictly above this average.
6. Hold a selected fund at a weight of 1/3 if it is in an uptrend. Otherwise put
   its third into BIL, the Treasury bill ETF (our choice of instrument). It is
   not given to another country fund. BIL's weight is therefore 1/3 times the
   number of slots not held in a country fund, up to 100%. BIL is never ranked
   or trend-filtered. All unselected country funds have weight 0. There are no
   short positions or leverage.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  decision date's close is the current month-end close. (The engine's one forced
  initial decision is not a month-end; there the latest close stands in for it.)
* A fund with any of its 13 month-end closes missing, or with zero or undefined
  volatility, is left out of the ranking.
* Ties in score are broken by the order of the universe list.
* If fewer than 3 funds can be ranked, those available get 1/3 each (subject to
  the trend filter) and the unfilled slots go to BIL.
* lookback = 300 sessions (about 14 months) always contains 13 month-ends.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

COUNTRY_FUNDS = [
    "VNQ", "EWA", "EWK", "EWC", "EWQ", "EWG", "EWH", "EWI",
    "EWJ", "EWN", "ENOR", "EWS", "EWD", "EWL", "EWU",
]
CASH_FUND = "BIL"
RETURN_MONTHS = 12
SMA_MONTHS = 10
TOP_N = 3


class Strategy(BaseStrategy):
    universe = COUNTRY_FUNDS + [CASH_FUND]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        month_end = prices.groupby(prices.index.to_period("M")).last()

        scores: dict[str, float] = {}
        for ticker in COUNTRY_FUNDS:
            closes = month_end[ticker].iloc[-(RETURN_MONTHS + 1):]
            if len(closes) < RETURN_MONTHS + 1 or closes.isna().any():
                continue
            total_return = float(closes.iloc[-1] / closes.iloc[0]) - 1.0
            monthly = (closes / closes.shift(1) - 1.0).iloc[1:]
            vol = float(monthly.std(ddof=1))
            if not math.isfinite(vol) or vol <= 0.0:
                continue
            score = total_return / vol
            if math.isfinite(score):
                scores[ticker] = score

        # sorted() is stable, so ties keep the universe order.
        selected = sorted(scores, key=lambda t: -scores[t])[:TOP_N]

        target = {t: 0.0 for t in self.universe}
        held = 0
        for ticker in selected:
            closes = month_end[ticker]
            average = float(closes.iloc[-SMA_MONTHS:].mean())
            if float(closes.iloc[-1]) > average:
                target[ticker] = 1.0 / TOP_N
                held += 1

        target[CASH_FUND] = (TOP_N - held) / TOP_N
        return target

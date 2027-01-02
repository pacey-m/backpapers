"""G10 currency momentum: one-month winners minus losers.

Paper: Filippou, I., Gozluklu, A. E. and Taylor, M. P. (2018), "Global Political
Risk and Currency Momentum", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109018000686

Rules (meta.json "rules"):
1. Universe: the nine non-US G10 currencies (EUR, GBP, AUD, NZD, JPY, CHF, CAD,
   NOK, SEK), each measured and traded against the US dollar through EUR_USD,
   GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK.
2. Signal: for each currency, compute its one-month excess return against the
   dollar. Let S be units of the foreign currency per dollar (the price of a
   USD_XXX pair, or 1 divided by the price of an XXX_USD pair). The excess
   return is (r_foreign - r_USD)/12 minus (S_now/S_previous - 1). S_now is taken
   at the current month-end and S_previous at the previous month-end. The annual
   interest-rate difference r_foreign - r_USD is the one known at the previous
   month-end.
3. Timing: decide on the last session of each month, using a formation period of
   exactly the one month just ended, with no skipped days.
4. Ranking: sort the nine currencies by this excess return. The winner portfolio
   is the 2 currencies with the highest values and the loser portfolio is the 2
   with the lowest.
5. Weights: long the winners and short the losers, equally weighted within each
   side. Each winner gets +50% of NAV and each loser -50% of NAV (gross 200%).
   A long currency position in a USD_XXX pair is a negative weight in that pair,
   and a short currency position is a positive weight. The other five currencies
   get zero.
6. Holding: keep the positions for one month, until the next month-end ranking
   replaces them.

Implementation notes
* The previous month-end is the last session in the window before the decision
  date's calendar month. Each pair uses its last available price and rate
  difference on or before that date.
* ctx.carry_history holds r(base) - r(quote), so it is r_foreign - r_USD for an
  XXX_USD pair and its negative for a USD_XXX pair.
* The decision date's close is S_now. On the engine's forced initial decision,
  which may not be a month-end, the latest close stands in for it.
* Ties are broken by the order of the instrument list. A currency with a missing
  signal is skipped; with fewer than 4 signals nothing is held.
* lookback = 30 weekdays always reaches the previous month-end.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

N_SIDE = 2
SIDE_WEIGHT = 0.50
MONTHS_PER_YEAR = 12.0


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        earlier = prices.index[prices.index.to_period("M") < ctx.date.to_period("M")]
        if len(earlier) == 0 or ctx.carry_history is None:
            return {}
        previous_month_end = earlier[-1]

        signals: dict[str, float] = {}
        for pair in self.universe:
            signal = self._excess_return(pair, prices, ctx.carry_history, previous_month_end)
            if signal is not None:
                signals[pair] = signal
        if len(signals) < 2 * N_SIDE:
            return {}

        # Stable sort: equal signals keep the order of the instrument list.
        ranked = sorted(signals, key=lambda pair: -signals[pair])
        target = {pair: 0.0 for pair in self.universe}
        for pair in ranked[:N_SIDE]:
            target[pair] = SIDE_WEIGHT * self._direction(pair)
        for pair in ranked[-N_SIDE:]:
            target[pair] = -SIDE_WEIGHT * self._direction(pair)
        return target

    def _direction(self, pair: str) -> float:
        """Sign of the pair weight that is long the foreign currency."""
        return -1.0 if pair.startswith("USD_") else 1.0

    def _excess_return(
        self,
        pair: str,
        prices: pd.DataFrame,
        carry_history: pd.DataFrame,
        previous_month_end: pd.Timestamp,
    ) -> float | None:
        """One-month excess return of the pair's foreign currency against the dollar."""
        if pair not in prices.columns or pair not in carry_history.columns:
            return None
        past_prices = prices[pair].loc[:previous_month_end].dropna()
        past_rates = carry_history[pair].loc[:previous_month_end].dropna()
        if past_prices.empty or past_rates.empty:
            return None

        price_now = float(prices[pair].iloc[-1])
        price_previous = float(past_prices.iloc[-1])
        if not (price_now > 0.0 and price_previous > 0.0):
            return None

        # S = foreign currency per dollar.
        if pair.startswith("USD_"):
            spot_ratio = price_now / price_previous
        else:
            spot_ratio = price_previous / price_now
        rate_difference = self._direction(pair) * float(past_rates.iloc[-1])

        excess = rate_difference / MONTHS_PER_YEAR - (spot_ratio - 1.0)
        return excess if math.isfinite(excess) else None

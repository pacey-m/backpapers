"""Value and Momentum Everywhere: G10 currency value-momentum combination.

Paper: Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), "Value and
Momentum Everywhere", The Journal of Finance 68(3), 929-985.
doi:10.1111/jofi.12021

Rules (meta.json "rules"):
1. The universe is ten currencies: EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK, SEK
   and USD. The nine non-dollar currencies are traded against the dollar
   (EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK,
   USD_SEK).
2. For each non-dollar currency, build a daily total-return index from the
   dollar investor's side: each weekday's return is the change in the currency's
   dollar value plus that currency's interest rate minus the US rate, accrued
   over one weekday (annual difference divided by 260). The dollar's own index is
   constant, so its return is zero.
3. Momentum signal, at each month-end: the total return from the month-end 12
   months earlier to the month-end 1 month earlier.
4. Value signal, at each month-end: minus the total return, including the
   interest differential, over the past five years (from the month-end 60 months
   earlier to the current month-end).
5. For each signal separately, rank all ten currencies, the dollar included, from
   1 (lowest signal) to 10 (highest), giving ties the average rank. Each
   currency's weight is proportional to its rank minus the average rank (5.5).
6. Scale each signal's weights so that the long side sums to +1 and the short
   side to -1. Without ties this is (rank - 5.5) x 0.08.
7. The combined weight of each currency is 0.5 times its value weight plus 0.5
   times its momentum weight. The position in each CCY_USD pair is the currency's
   combined weight, and the position in each USD_CCY pair is minus that weight.
   The dollar's own weight is not traded.
8. Rebalance at the last weekday of each month to the new weights and hold them
   until the next month-end.

Implementation notes
* A currency's dollar value is the price of CCY_USD, or 1 / price of USD_CCY.
  ctx.carry_history is r(base) - r(quote), so its sign is flipped for USD_CCY.
* The return from session t-1 to t earns the rate known at t-1. A missing rate
  is carried forward from the last known one.
* Month-end values are the last of each calendar month in the window. The forced
  initial decision is not a month-end; there the latest close stands in for it.
* A currency without the history for a signal is left out of that signal's
  ranking: weights are the rank minus the mean rank of those present, with each
  side rescaled to 1. It gets zero weight from that signal.
* The combined weights are not rescaled, so offsetting value and momentum
  positions reduce gross exposure.
* lookback = 1330 weekdays covers the 61 month-ends the value signal needs.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

CURRENCY = {
    "EUR_USD": "EUR",
    "GBP_USD": "GBP",
    "AUD_USD": "AUD",
    "NZD_USD": "NZD",
    "USD_JPY": "JPY",
    "USD_CHF": "CHF",
    "USD_CAD": "CAD",
    "USD_NOK": "NOK",
    "USD_SEK": "SEK",
}
HOME = "USD"
DAYS_PER_YEAR = 260.0
MOMENTUM_MONTHS = 12
SKIP_MONTHS = 1
VALUE_MONTHS = 60
VALUE_SHARE = 0.5
MOMENTUM_SHARE = 0.5


def _rank_weights(signal: pd.Series) -> pd.Series:
    """Rank-minus-mean weights, long side summing to +1 and short side to -1."""
    ranks = signal.dropna().rank(method="average")
    raw = ranks - ranks.mean()
    long_side = float(raw[raw > 0].sum())
    return raw / long_side if long_side > 0.0 else raw * 0.0


class Strategy(BaseStrategy):
    universe = list(CURRENCY)
    rebalance = "M"
    lookback = 1330

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        pairs = self.universe
        # +1 where the currency is the base (CCY_USD), -1 where the dollar is (USD_CCY).
        sign = pd.Series({p: 1.0 if p.endswith("_USD") else -1.0 for p in pairs})

        usd_value = prices[pairs].pow(sign, axis=1)
        rates = ctx.carry_history.reindex(columns=pairs).ffill().shift(1).reindex(prices.index)
        daily = usd_value.pct_change() + rates.mul(sign, axis=1) / DAYS_PER_YEAR
        index = (1.0 + daily).cumprod()
        month_end = index.groupby(index.index.to_period("M")).last()

        momentum = month_end.iloc[-1 - SKIP_MONTHS] / month_end.iloc[-1 - MOMENTUM_MONTHS] - 1.0
        value = -(month_end.iloc[-1] / month_end.iloc[-1 - VALUE_MONTHS] - 1.0)

        currencies = [CURRENCY[p] for p in pairs] + [HOME]
        combined = pd.Series(0.0, index=currencies)
        for share, signal in ((VALUE_SHARE, value), (MOMENTUM_SHARE, momentum)):
            ten = signal.rename(index=CURRENCY)
            ten[HOME] = 0.0
            combined += share * _rank_weights(ten).reindex(currencies, fill_value=0.0)

        return {p: float(sign[p] * combined[CURRENCY[p]]) for p in pairs}

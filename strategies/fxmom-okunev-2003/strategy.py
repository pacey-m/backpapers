"""Moving-average momentum across major currencies.

Paper: Okunev, J. and White, D. R. (2003), "Do Momentum-Based Strategies Still
Work in Foreign Currency Markets?", Journal of Financial and Quantitative
Analysis 38(2), 425-447. doi:10.2307/4126758

Rules (meta.json "rules"):
1. Currencies ranked: EUR, GBP, AUD, JPY, CHF, CAD and USD.
2. Express each non-dollar currency as its value in US dollars: use EUR_USD,
   GBP_USD and AUD_USD as quoted, and use 1/price for USD_JPY, USD_CHF and
   USD_CAD.
3. At each month-end (last session of the month), take the month-end closes of
   these dollar values, one per calendar month, using the last available close
   in each month.
4. For each currency, the signal is the latest month-end value (1-month short
   moving average) divided by the simple average of the last 12 month-end values
   (long moving average, including the current one), minus 1.
5. The US dollar's signal is 0.
6. Rank the seven currencies by signal. Go long the one currency with the highest
   signal and short the one with the lowest. Break ties by the order EUR, GBP,
   AUD, JPY, CHF, CAD, USD.
7. Each non-dollar leg has a notional of 100% of NAV. A long position is +1.0 in
   EUR_USD, GBP_USD or AUD_USD, or -1.0 in USD_JPY, USD_CHF or USD_CAD. A short
   position has the opposite sign.
8. If the dollar is the long or short leg, it needs no position of its own, so
   only the other leg is held (gross exposure 100%). Otherwise both legs are
   held (gross exposure 200%).
9. All other pairs have weight 0. Positions are held until the next month-end,
   when the ranking is recomputed.
10. Hold no positions until 12 month-end values are available for all six pairs.

Implementation notes
* Ties: the long leg is picked first (the earliest currency in the order among
  those with the highest signal), then the short leg from the remaining
  currencies (again the earliest in the order among those with the lowest).
* The decision date's close is the current month's value. The engine's one forced
  initial decision is not a month-end; there the latest close stands in for it.
* The signal uses spot rates only; the engine applies the rollover to positions.
* lookback = 300 weekdays (about 14 months) covers the 12 month-end values.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

LONG_MONTHS = 12
NOTIONAL = 1.0
HOME = "USD"
# Currency -> (pair, sign of the pair position that is long the currency).
# The order of the keys, followed by USD, is the tie-break order.
LEGS = {
    "EUR": ("EUR_USD", 1.0),
    "GBP": ("GBP_USD", 1.0),
    "AUD": ("AUD_USD", 1.0),
    "JPY": ("USD_JPY", -1.0),
    "CHF": ("USD_CHF", -1.0),
    "CAD": ("USD_CAD", -1.0),
}


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "USD_JPY", "USD_CHF", "USD_CAD"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {pair: 0.0 for pair in self.universe}

        dollar_values = pd.DataFrame(
            {
                ccy: prices[pair] if sign > 0 else 1.0 / prices[pair]
                for ccy, (pair, sign) in LEGS.items()
            }
        )
        month_end = dollar_values.groupby(dollar_values.index.to_period("M")).last()
        window = month_end.iloc[-LONG_MONTHS:]
        if len(window) < LONG_MONTHS or window.isna().any().any():
            return flat

        ratios = window.iloc[-1] / window.mean() - 1.0
        signals = {ccy: float(ratios[ccy]) for ccy in LEGS}
        signals[HOME] = 0.0

        # max/min return the first of tied entries, which follows the tie order.
        long_ccy = max(signals, key=signals.get)
        short_ccy = min((c for c in signals if c != long_ccy), key=signals.get)

        target = dict(flat)
        for ccy, direction in ((long_ccy, 1.0), (short_ccy, -1.0)):
            if ccy != HOME:
                pair, sign = LEGS[ccy]
                target[pair] = direction * sign * NOTIONAL
        return target

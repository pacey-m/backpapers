"""G10 currency value via long-term reversal.

Paper: Asness, C. S., Frazzini, A., Israel, R. and Moskowitz, T. J. (2015),
"Fact, Fiction, and Value Investing", The Journal of Portfolio Management
42(1). doi:10.3905/jpm.2015.42.1.034

Rules (meta.json "rules"):
1. The ranking covers ten currencies: USD, EUR, GBP, AUD, NZD, JPY, CHF, CAD,
   NOK and SEK.
2. Decide on the last session of each month, using daily closes on the forex
   weekday calendar.
3. For each non-dollar currency, form its price in US dollars: the pair's close
   for EUR_USD, GBP_USD, AUD_USD and NZD_USD, and 1 divided by the close for
   USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK. The dollar's price is
   always 1.
4. The signal is each currency's spot return over the past 650 sessions (about
   2.5 years): price today divided by price 650 sessions earlier, minus 1. The
   dollar's signal is 0. Interest-rate differences are not included.
5. Rank the ten currencies by this return. The three with the lowest returns are
   the cheap (long) group and the three with the highest returns are the
   expensive (short) group.
6. Each non-dollar currency in the long group gets an exposure of +1/3 of NAV to
   that currency, and each one in the short group gets -1/3. For CCY_USD pairs
   the pair weight equals the currency exposure; for USD_CCY pairs it is the
   negative of the currency exposure.
7. If the dollar falls in the long or short group, it gets no separate position.
   The other five or six selected positions keep their 1/3 weights, so gross
   exposure is at most 2.
8. Currencies in the middle four have zero weight. Weights are held until the
   next month-end.
9. If any of the nine pairs lacks the 650 sessions of history needed, hold no
   positions.

Implementation notes
* A return over 650 sessions needs 651 closes: today's and the one 650 rows
  earlier. The window is slightly longer (660) so that an isolated missing close
  at the start of the span can be forward-filled.
* Ties in the ranking are broken by currency code.
* The engine's one forced initial decision is not a month-end; there the latest
  close is used as "today".
* Rollover (carry) is applied by the engine and is not part of the signal.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_SESSIONS = 650
GROUP_SIZE = 3
EXPOSURE = 1.0 / 3.0

# Currency -> (pair, sign). +1: CCY_USD pair; -1: USD_CCY pair.
PAIRS = {
    "EUR": ("EUR_USD", 1.0),
    "GBP": ("GBP_USD", 1.0),
    "AUD": ("AUD_USD", 1.0),
    "NZD": ("NZD_USD", 1.0),
    "JPY": ("USD_JPY", -1.0),
    "CHF": ("USD_CHF", -1.0),
    "CAD": ("USD_CAD", -1.0),
    "NOK": ("USD_NOK", -1.0),
    "SEK": ("USD_SEK", -1.0),
}


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD",
        "GBP_USD",
        "AUD_USD",
        "NZD_USD",
        "USD_JPY",
        "USD_CHF",
        "USD_CAD",
        "USD_NOK",
        "USD_SEK",
    ]
    rebalance = "M"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {pair: 0.0 for pair in self.universe}
        if len(prices) < RETURN_SESSIONS + 1:
            return flat

        filled = prices.ffill()
        now = filled.iloc[-1]
        then = filled.iloc[-(RETURN_SESSIONS + 1)]

        signals = {"USD": 0.0}
        for currency, (pair, sign) in PAIRS.items():
            close_now = float(now[pair])
            close_then = float(then[pair])
            # NaN fails both comparisons, so missing history also lands here.
            if not (close_now > 0.0 and close_then > 0.0):
                return flat
            usd_now = close_now if sign > 0 else 1.0 / close_now
            usd_then = close_then if sign > 0 else 1.0 / close_then
            signals[currency] = usd_now / usd_then - 1.0

        ranked = sorted(signals, key=lambda code: (signals[code], code))
        cheap = ranked[:GROUP_SIZE]
        expensive = ranked[-GROUP_SIZE:]

        target = dict(flat)
        for currency, (pair, sign) in PAIRS.items():
            if currency in cheap:
                target[pair] = sign * EXPOSURE
            elif currency in expensive:
                target[pair] = -sign * EXPOSURE
        return target

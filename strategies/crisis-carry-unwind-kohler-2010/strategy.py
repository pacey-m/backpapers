"""Short carry for two months after a currency stress jump.

Paper: Kohler, M. (2010), "Exchange Rates During Financial Crises", BIS
Quarterly Review, March 2010. https://www.bis.org/publ/qtrpdf/r_qt1003f.htm
The paper measures the crisis pattern but tests no trade: the trading rule is
ours.

Rules (meta.json "rules"):
1. Universe: the ten G10 currencies (USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD,
   NOK, SEK), held through nine pairs against the dollar. A currency's interest
   rate is measured relative to the dollar: the pair's rate difference for EUR,
   GBP, AUD and NZD, its negative for JPY, CHF, CAD, NOK and SEK, and zero for
   USD.
2. Stress measure, computed every weekday: for each of the nine pairs, the
   annualised standard deviation of its daily returns over the last 21 weekdays;
   then the simple average of the nine (our choice; it stands in for the jump in
   uncertainty and risk aversion that the paper reads from the VIX and
   currency-option volatility).
3. A crisis date is a weekday on which the stress measure is above the 90th
   percentile of its own values over the previous 1,300 weekdays (today
   excluded), after being at or below its threshold on the previous weekday (our
   choice). Signals that occur while an earlier crisis window is still open are
   ignored.
4. On the crisis date, average each currency's relative interest rate over the
   130 weekdays (about six months) ending that day, and rank the ten currencies
   on this average.
5. Sell short the three currencies with the highest average rate and buy the
   three with the lowest, each with a weight of one third of NAV (three per side
   and equal weights are our choice). A weight on a currency quoted as USD_XXX
   is entered on the pair with the opposite sign; the dollar needs no trade of
   its own, and the other four currencies are not held.
6. Keep this selection unchanged for two calendar months after the crisis date,
   then close all positions (on the first weekday on or after the date two
   months later).
7. Outside these two-month windows hold no position, which is expected to be
   well over two thirds of the time (our choice).

Implementation notes
* The crisis windows are path dependent, so the whole history is used
  (expanding = True) and the sequence of crisis dates is rebuilt on every call,
  starting with the first day on which a crossing can be measured.
* The threshold of day t uses the stress values of days t-1300 to t-1; the
  previous day is compared with its own threshold.
* The standard deviation is the sample one, annualised with 260 weekdays. The
  90th percentile is linearly interpolated.
* A window opened on d is open for weekdays before d plus two calendar months.
  A crossing on the exit day or later can open a new window.
* Weights are set on the crisis date and then left to drift ("no change"). If
  the first decision falls inside an open window, the selection fixed at that
  window's crisis date is entered.
* Ties in the ranking are broken by currency code. If the rates needed for the
  ranking are not available, nothing is held.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

STRESS_DAYS = 21
THRESHOLD_DAYS = 1300
THRESHOLD_QUANTILE = 0.90
RATE_DAYS = 130
HOLD_MONTHS = 2
N_SIDE = 3
WEIGHT = 1.0 / 3.0
DAYS_PER_YEAR = 260

# currency -> (pair, sign): sign is +1 if the currency is the base of the pair, -1 if it is the quote
CURRENCY_PAIRS = {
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
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD", "USD_JPY",
        "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "D"
    # 21 returns, 1,300 earlier stress values, and the previous day's threshold
    lookback = STRESS_DAYS + THRESHOLD_DAYS + 2
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        today = prices.index[-1]
        crisis = self._last_crisis_date(prices)
        if crisis is None or today >= crisis + pd.DateOffset(months=HOLD_MONTHS):
            if ctx.holdings:
                return {pair: 0.0 for pair in self.universe}
            return None
        if today > crisis and ctx.holdings:
            return None
        return self._selection(ctx, crisis)

    def _last_crisis_date(self, prices: pd.DataFrame) -> pd.Timestamp | None:
        """Walk forward through the upward crossings and return the latest accepted crisis date."""
        returns = prices[self.universe].ffill().pct_change()
        volatility = returns.rolling(STRESS_DAYS).std() * math.sqrt(DAYS_PER_YEAR)
        stress = volatility.mean(axis=1, skipna=False)
        threshold = stress.rolling(THRESHOLD_DAYS).quantile(THRESHOLD_QUANTILE).shift(1)
        above = stress > threshold
        at_or_below = stress <= threshold
        crossing = above & at_or_below.shift(1, fill_value=False)

        crisis = None
        window_end = None
        for date in prices.index[crossing.to_numpy(dtype=bool)]:
            if window_end is None or date >= window_end:
                crisis = date
                window_end = date + pd.DateOffset(months=HOLD_MONTHS)
        return crisis

    def _selection(self, ctx: Context, crisis: pd.Timestamp) -> dict[str, float]:
        """The long-short weights fixed at the crisis date."""
        target = {pair: 0.0 for pair in self.universe}
        if ctx.carry_history is None:
            return target
        history = ctx.carry_history.loc[:crisis].iloc[-RATE_DAYS:]
        if len(history) < RATE_DAYS:
            return target

        rates = {"USD": 0.0}
        for currency, (pair, sign) in CURRENCY_PAIRS.items():
            if pair not in history.columns:
                return target
            average = float(history[pair].mean())
            if not math.isfinite(average):
                return target
            rates[currency] = sign * average

        ranked = sorted(rates, key=lambda currency: (rates[currency], currency))
        positions = {currency: WEIGHT for currency in ranked[:N_SIDE]}
        positions.update({currency: -WEIGHT for currency in ranked[-N_SIDE:]})
        for currency, weight in positions.items():
            if currency != "USD":
                pair, sign = CURRENCY_PAIRS[currency]
                target[pair] = sign * weight
        return target

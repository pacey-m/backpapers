"""G10 currency style-factor momentum.

Paper: Kim, S. (2021), "Tactical factor allocation for multifactor portfolios",
Applied Economics Letters. doi:10.1080/13504851.2021.1893893

Rules (meta.json "rules"):
1. Universe: the nine foreign currencies EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK
   and SEK against USD. For each, build a foreign-currency price in US dollars:
   the pair's close for EUR_USD, GBP_USD, AUD_USD and NZD_USD, and 1 divided by
   the close for USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK.
2. Decide on the last session of each month. A month-end price is the close on
   the last available session of a calendar month, with the decision date as the
   latest one. Month-end t is the current one and t-k is k months earlier.
3. Every factor portfolio is long 3 currencies at +1/3 each and short 3
   currencies at -1/3 each, with zero weight in the other 3. Break ranking ties
   by currency code in alphabetical order.
4. Carry portfolio: take each currency's annual interest rate minus the US rate
   on the decision date. Go long the 3 highest and short the 3 lowest.
5. Momentum portfolio formed at a month-end s: rank by the spot return from
   month-end s-12 to s. Go long the 3 highest and short the 3 lowest.
6. Reversal portfolio formed at a month-end s: rank by the spot return from
   month-end s-18 to s. Go long the 3 lowest (biggest losers) and short the 3
   highest (biggest winners).
7. Trailing 12-month return of momentum and of reversal: for each s from t-12 to
   t-1, form the portfolio at s using only prices up to s, and compute its return
   over the next month as the sum of weight times the currency's spot return
   from s to s+1. Compound these 12 monthly returns (product of 1 + r, minus 1).
8. Trailing 12-month return of carry (approximation, because only the decision
   date's interest rates are used): take the current carry portfolio and compute
   the sum of weight times (the currency's spot return from month-end t-12 to t,
   plus the current annual rate difference against the US dollar).
9. Select the factors whose trailing 12-month return is strictly above zero. The
   target is the simple average of the current portfolios (formed at t) of the
   selected factors, so each gets an equal share of 1/n. Net the weights
   currency by currency.
10. If no factor has a positive trailing return, hold nothing.
11. Convert foreign-currency weights to pair weights: keep the sign for EUR_USD,
    GBP_USD, AUD_USD and NZD_USD, and reverse it for USD_JPY, USD_CHF, USD_CAD,
    USD_NOK and USD_SEK. Gross exposure is at most 2.

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  engine's one forced initial decision is not a month-end; there the latest close
  stands in for month-end t.
* ctx.carry[pair] is r(base) - r(quote), so it is negated for the USD_XXX pairs
  to give the foreign rate minus the US rate. The annual figure is added once to
  the 12-month spot return.
* A currency with missing data is left out of that ranking. A factor is not
  selected if fewer than 6 currencies can be ranked, or if its trailing return
  cannot be computed in full.
* Ties: the 3 longs are picked first, then the 3 shorts from the remaining
  currencies, each time taking tied currencies in alphabetical order.
* Reversal needs month-ends t-30 to t; lookback = 700 weekdays covers them.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

# currency code -> (pair, sign): +1 if the pair is XXX_USD, -1 if it is USD_XXX
CURRENCIES = {
    "AUD": ("AUD_USD", 1.0),
    "CAD": ("USD_CAD", -1.0),
    "CHF": ("USD_CHF", -1.0),
    "EUR": ("EUR_USD", 1.0),
    "GBP": ("GBP_USD", 1.0),
    "JPY": ("USD_JPY", -1.0),
    "NOK": ("USD_NOK", -1.0),
    "NZD": ("NZD_USD", 1.0),
    "SEK": ("USD_SEK", -1.0),
}
N_SIDE = 3
MOMENTUM_MONTHS = 12
REVERSAL_MONTHS = 18
TRAILING_MONTHS = 12


def _portfolio(signal: pd.Series) -> pd.Series | None:
    """Long the 3 highest signals, short the 3 lowest; None if under 6 values."""
    valid = signal.dropna()
    if len(valid) < 2 * N_SIDE:
        return None
    longs = sorted(valid.index, key=lambda c: (-valid[c], c))[:N_SIDE]
    rest = [c for c in valid.index if c not in longs]
    shorts = sorted(rest, key=lambda c: (valid[c], c))[:N_SIDE]
    weights = {c: 1.0 / N_SIDE for c in longs}
    weights.update({c: -1.0 / N_SIDE for c in shorts})
    return pd.Series(weights)


def _formed(month_end: pd.DataFrame, s: int, months: int, direction: float) -> pd.Series | None:
    """Portfolio formed at month-end row s from the spot return over ``months``.

    direction is +1 for momentum (buy winners) and -1 for reversal (buy losers).
    """
    if s - months < 0:
        return None
    spot_return = month_end.iloc[s] / month_end.iloc[s - months] - 1.0
    return _portfolio(direction * spot_return)


def _trailing_return(month_end: pd.DataFrame, months: int, direction: float) -> float | None:
    """Compounded return of the portfolios formed at t-12 ... t-1."""
    t = len(month_end) - 1
    growth = 1.0
    for s in range(t - TRAILING_MONTHS, t):
        held = _formed(month_end, s, months, direction)
        if held is None:
            return None
        next_return = month_end.iloc[s + 1][held.index] / month_end.iloc[s][held.index] - 1.0
        if next_return.isna().any():
            return None
        growth *= 1.0 + float((held * next_return).sum())
    return growth - 1.0


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD", "USD_JPY",
        "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        spot = pd.DataFrame(
            {
                code: prices[pair] if sign > 0 else 1.0 / prices[pair]
                for code, (pair, sign) in CURRENCIES.items()
            }
        )
        month_end = spot.groupby(spot.index.to_period("M")).last()
        t = len(month_end) - 1
        selected: list[pd.Series] = []

        # Carry: ranked on the current rate difference, foreign minus US.
        rates = pd.Series(
            {
                code: sign * ctx.carry[pair]
                for code, (pair, sign) in CURRENCIES.items()
                if pair in ctx.carry
            },
            dtype=float,
        )
        carry = _portfolio(rates)
        if carry is not None and t >= TRAILING_MONTHS:
            spot_return = month_end.iloc[t] / month_end.iloc[t - TRAILING_MONTHS] - 1.0
            total = spot_return[carry.index] + rates[carry.index]
            if not total.isna().any() and float((carry * total).sum()) > 0.0:
                selected.append(carry)

        # Momentum and reversal.
        for months, direction in ((MOMENTUM_MONTHS, 1.0), (REVERSAL_MONTHS, -1.0)):
            current = _formed(month_end, t, months, direction)
            trailing = _trailing_return(month_end, months, direction)
            if current is not None and trailing is not None and trailing > 0.0:
                selected.append(current)

        if not selected:
            return {pair: 0.0 for pair in self.universe}

        target = pd.Series(0.0, index=list(CURRENCIES))
        for factor in selected:
            target = target + factor.reindex(target.index, fill_value=0.0)
        target = target / len(selected)

        return {pair: float(sign * target[code]) for code, (pair, sign) in CURRENCIES.items()}

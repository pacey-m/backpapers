"""Composite FX style portfolio: carry, momentum and value (G10 against the dollar).

Paper: Kroencke, T. A., Schindler, F. and Schrimpf, A. (2014), "International
Diversification Benefits with Foreign Exchange Investment Styles", Review of
Finance. doi:10.1093/rof/rft047

Rules (meta.json "rules"):
1. Universe: the nine G10 currencies other than the dollar (EUR, GBP, AUD, NZD,
   JPY, CHF, CAD, NOK, SEK), each measured as the US dollar value of one unit of
   the currency. For USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK this is 1
   divided by the pair's price; for the other four pairs it is the price itself.
2. Decide on the last session of each month. All month-end prices are the closes
   on the last session of a calendar month.
3. Carry signal: the currency's annual interest rate minus the US dollar rate on
   the decision date (the pair's rate difference, with its sign reversed for
   pairs quoted as USD_XXX).
4. Momentum signal: the currency's 3-month excess return, computed as its value
   at the current month-end divided by its value at the month-end three months
   earlier, minus 1, plus 0.25 times the current carry signal (as a fraction) to
   approximate the interest earned.
5. Value signal: the average of the currency's daily values from 680 to 551
   sessions before the decision date (both inclusive), divided by its value on
   the decision date, minus 1. A higher number means the currency has become
   cheaper against its level about two and a half years ago.
6. For each of the three signals separately, rank the nine currencies. Give the
   three highest a weight of +1/3 each, the three lowest a weight of -1/3 each,
   and the middle three zero.
7. Composite currency weight: the simple average of the currency's three style
   weights. No volatility scaling or further leverage.
8. Convert to pair weights: for EUR_USD, GBP_USD, AUD_USD and NZD_USD the pair
   weight equals the currency weight; for the five USD_XXX pairs it is the
   currency weight with its sign reversed.
9. Hold the weights until the next month-end. Gross exposure is at most 200% of
   NAV and is usually lower because the styles partly offset each other.

Implementation notes
* ctx.carry[pair] = r(base) - r(quote) is already a yearly fraction (0.03 = 3%).
* "Sessions before" counts rows back from the decision date (offset 0). If fewer
  than 681 rows are available, the value signal averages the rows that exist at
  offsets 551 and beyond; with none, the value style has zero weights.
* A currency without a signal (for example a missing rate difference) is left
  out of that style's ranking. With fewer than 6 valid currencies the style has
  zero weights. The composite is always divided by 3.
* Ranking ties are broken by the instrument order (earlier ranks higher).
* The engine's forced initial decision is not a month-end; there the latest
  close stands in for the current month-end close.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
    "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
]
MOMENTUM_MONTHS = 3
CARRY_FRACTION = 0.25
VALUE_NEAR_OFFSET = 551
VALUE_FAR_OFFSET = 680
LEG_SIZE = 3
MIN_VALID = 6
N_STYLES = 3


def _sign(pair: str) -> int:
    """+1 if a long pair position is long the non-dollar currency, else -1."""
    return -1 if pair.startswith("USD_") else 1


def _style_positions(signal: dict[str, float]) -> dict[str, int]:
    """+1 for the three highest signals, -1 for the three lowest."""
    valid = [p for p in PAIRS if math.isfinite(signal.get(p, math.nan))]
    if len(valid) < MIN_VALID:
        return {}
    ranked = sorted(valid, key=lambda p: signal[p], reverse=True)
    positions = {p: 1 for p in ranked[:LEG_SIZE]}
    positions.update({p: -1 for p in ranked[-LEG_SIZE:]})
    return positions


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = VALUE_FAR_OFFSET + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # US dollar value of one unit of each currency, keyed by pair name.
        values = pd.DataFrame(
            {p: prices[p] if _sign(p) > 0 else 1.0 / prices[p] for p in PAIRS}
        )
        current = values.iloc[-1]

        carry = {p: _sign(p) * float(ctx.carry.get(p, math.nan)) for p in PAIRS}

        month_end = values.groupby(values.index.to_period("M")).last()
        momentum: dict[str, float] = {}
        if len(month_end) > MOMENTUM_MONTHS:
            past = month_end.iloc[-1 - MOMENTUM_MONTHS]
            momentum = {
                p: float(current[p] / past[p] - 1.0) + CARRY_FRACTION * carry[p]
                for p in PAIRS
            }

        rows = len(values)
        start = max(rows - 1 - VALUE_FAR_OFFSET, 0)
        stop = max(rows - VALUE_NEAR_OFFSET, 0)
        value: dict[str, float] = {}
        if stop > start:
            old_average = values.iloc[start:stop].mean()
            value = {p: float(old_average[p] / current[p] - 1.0) for p in PAIRS}

        styles = [_style_positions(s) for s in (carry, momentum, value)]

        weights: dict[str, float] = {}
        for p in PAIRS:
            score = sum(style.get(p, 0) for style in styles)
            currency_weight = score / (LEG_SIZE * N_STYLES)
            weights[p] = float(_sign(p) * currency_weight)
        return weights

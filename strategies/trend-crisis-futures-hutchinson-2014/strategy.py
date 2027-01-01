"""Diversified futures trend following with 1 to 12 month signals.

Paper: Hutchinson, M. C. and O'Brien, J. J. (2014), "Is This Time Different?
Trend-Following and Financial Crises", The Journal of Alternative Investments
17(2). doi:10.3905/jai.2014.17.2.082

Rules (meta.json "rules"):
1. Trade four asset classes of instruments. Equity indices: the ES, NQ, RTY and
   YM futures. Government bonds: the ZT, ZF, ZN and ZB futures. Commodities: the
   CJ, KT, HG, ZC, TT, GC, HE, CL, LE, NG, HO, PA, PL, RB, SI, ZM, ZL, ZS, YO
   and ZW futures (all written with the =F suffix). Currencies: currency pairs,
   defined in the next rule.
2. The currency instruments are all 28 pairs among eight currencies: USD, AUD
   (6A=F), GBP (6B=F), CAD (6C=F), EUR (6E=F), JPY (6J=F), NZD (6N=F) and CHF
   (6S=F). The daily excess return of the pair long X, short Y is
   (1 + r_X) / (1 + r_Y) - 1, where r is the daily return of that currency's
   future and r is 0 for USD. Each pair is a separate instrument with its own
   signal, volatility and position.
3. Decide on the last session of each month and hold the positions for one
   month, until the next month-end decision.
4. For each instrument (future or currency pair) and each lookback k = 1, 2,
   ..., 12 months, take the cumulative excess return (compounded daily returns)
   from the month-end k months ago to the current month-end, with no skipped
   month. The signal for that k is +1 if the return is positive and -1 if it is
   negative (0 if exactly zero, our choice).
5. The instrument's momentum M is the simple average of its twelve signals, so
   it lies between -1 and +1.
6. Estimate each instrument's ex-ante annualised volatility from its daily
   returns up to the decision date (for a currency pair, the pair's own daily
   returns) as the square root of 261 times the exponentially weighted variance
   around the exponentially weighted mean. The weights decay by delta = 60/61
   per day, which gives a centre of mass of 60 days.
7. The unscaled position of an instrument is M times a target volatility divided
   by its ex-ante volatility. The target is 20% (our choice: the authors use
   40%, which they call arbitrary).
8. Weight the classes and the instruments within them equally: each instrument's
   weight is its position divided by the number of instruments with a valid
   signal and volatility in its class, then divided by four. In the currency
   class the count is the number of valid pairs. Nothing else is held, and there
   are no stops or filters.
9. Turn the currency pair weights into futures weights: a pair weight w adds +w
   to the future of X and -w to the future of Y. A USD leg needs no position.
   Sum these over all pairs to get each currency future's net weight.
10. If the sum of absolute futures weights, after netting, exceeds 2, scale all
    weights down by the same factor so that the sum equals 2 (our choice, forced
    by the engine's limit).

Implementation notes
* An instrument is valid if it has at least 252 daily returns in the window, a
  value in each of the last 13 calendar months and a finite, positive
  volatility. A pair needs this for its joint history (dates where both legs
  have a return).
* Month-end values are the last value of each calendar month of the cumulative
  return index. The decision date is month-end 0. (On the engine's forced
  initial decision, which is not a month-end, the latest close stands in.)
* Pairs are oriented with the earlier currency in CURRENCY_LEGS as X, so USD is
  always the short leg Y.
* The volatility uses the returns inside the lookback window of 300 sessions.
* A class with no valid instrument leaves its quarter unused.
* The gross cap is applied with a negligible margin (1e-9) so that rounding
  cannot push the sum above 2.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITIES = ["ES=F", "NQ=F", "RTY=F", "YM=F"]
BONDS = ["ZT=F", "ZF=F", "ZN=F", "ZB=F"]
COMMODITIES = [
    "CJ=F", "KT=F", "HG=F", "ZC=F", "TT=F", "GC=F", "HE=F", "CL=F", "LE=F", "NG=F",
    "HO=F", "PA=F", "PL=F", "RB=F", "SI=F", "ZM=F", "ZL=F", "ZS=F", "YO=F", "ZW=F",
]
FX_FUTURES = ["6A=F", "6B=F", "6C=F", "6E=F", "6J=F", "6N=F", "6S=F"]

USD = "USD"
CURRENCY_LEGS = FX_FUTURES + [USD]
PAIRS = [
    (long_leg, short_leg)
    for i, long_leg in enumerate(CURRENCY_LEGS)
    for short_leg in CURRENCY_LEGS[i + 1:]
]

N_CLASSES = 4
MAX_LOOKBACK_MONTHS = 12
MIN_RETURNS = 252
VOL_COM = 60
ANNUALISATION = 261
TARGET_VOL = 0.20
MAX_GROSS = 2.0
ROUNDING_MARGIN = 1e-9


def _position(returns: pd.Series, months: pd.PeriodIndex) -> float | None:
    """Unscaled position M * target / volatility, or None if not valid."""
    daily = returns.dropna()
    if len(daily) < MIN_RETURNS:
        return None

    growth = (1.0 + daily).cumprod()
    month_end = growth.groupby(growth.index.to_period("M")).last().reindex(months)
    if month_end.isna().any():
        return None

    variance = float(daily.ewm(com=VOL_COM).var(bias=True).iloc[-1])
    if not math.isfinite(variance) or variance <= 0.0:
        return None
    vol = math.sqrt(ANNUALISATION * variance)

    values = month_end.to_numpy()
    current = values[-1]
    past = values[:-1]  # the 12 earlier month-ends
    momentum = float(np.sign(current / past - 1.0).mean())
    return momentum * TARGET_VOL / vol


class Strategy(BaseStrategy):
    universe = EQUITIES + BONDS + COMMODITIES + FX_FUTURES
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        returns = prices / prices.shift(1) - 1.0
        months = pd.period_range(
            end=prices.index[-1].to_period("M"),
            periods=MAX_LOOKBACK_MONTHS + 1,
            freq="M",
        )
        target = {ticker: 0.0 for ticker in self.universe}

        # Equity, bond and commodity futures
        for members in (EQUITIES, BONDS, COMMODITIES):
            positions: dict[str, float] = {}
            for ticker in members:
                position = _position(returns[ticker], months)
                if position is not None:
                    positions[ticker] = position
            for ticker, position in positions.items():
                target[ticker] += position / len(positions) / N_CLASSES

        # Currency pairs, netted into the currency futures
        pair_positions: dict[tuple[str, str], float] = {}
        for long_leg, short_leg in PAIRS:
            short_return = 0.0 if short_leg == USD else returns[short_leg]
            pair_return = (1.0 + returns[long_leg]) / (1.0 + short_return) - 1.0
            position = _position(pair_return, months)
            if position is not None:
                pair_positions[(long_leg, short_leg)] = position
        for (long_leg, short_leg), position in pair_positions.items():
            weight = position / len(pair_positions) / N_CLASSES
            target[long_leg] += weight
            if short_leg != USD:
                target[short_leg] -= weight

        gross = sum(abs(weight) for weight in target.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS * (1.0 - ROUNDING_MARGIN) / gross
            target = {ticker: weight * scale for ticker, weight in target.items()}

        return {ticker: float(weight) for ticker, weight in target.items()}

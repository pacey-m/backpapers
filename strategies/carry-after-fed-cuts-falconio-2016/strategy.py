"""Currency carry only after US rate cuts.

Paper: Falconio, A. (2016), "Carry Trades and Monetary Conditions", ECB Working
Paper Series No 1968. doi:10.2139/ssrn.2854134

Rules (meta.json "rules"):
1. At the last session of each month, take for each of the nine foreign
   currencies its interest rate minus the US dollar rate, read from the pair's
   annual interest-rate difference. The sign is reversed for pairs quoted with
   the dollar as base (USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK).
2. Estimate the change in the US rate (our choice). On every session, take minus
   the median, across the nine currencies, of the one-session change in their
   rate minus the US rate. Add these daily estimates within each calendar month
   to get that month's US rate change. This uses all history available up to the
   decision date.
3. Keep a policy label through time. A month with an estimated US change of
   -0.10 percentage points or less makes it expansive. A month with +0.10
   percentage points or more makes it restrictive. Any smaller change leaves the
   previous label in place (the 0.10 threshold is our choice).
4. The label that includes the month just ending decides the position held over
   the following month.
5. If the label is expansive, rank the nine currencies by their rate minus the
   US rate. Buy the two highest with +50% of NAV each and sell the two lowest
   with -50% of NAV each, each against the dollar (two per side is our choice).
   Long a currency means long the pair for X_USD and short the pair for USD_X.
   Gross exposure is 200%.
6. If the label is restrictive, or no US rate change has been detected yet, hold
   no positions.

Implementation notes
* Rates are fractions a year (``ctx.carry[pair]`` = r(base) - r(quote)), so the
  0.10 percentage point threshold is 0.001, compared with a small tolerance.
* The label is recomputed from the whole of ``ctx.carry_history`` (plus the
  decision date's rates) at every call, so no state is kept.
* A currency's daily change needs a rate on both sessions. With fewer than 5
  such currencies the session's estimate is 0.
* The decision date's month counts with every session up to the decision date.
  At the engine's forced first decision, which is not a month-end, that month
  is incomplete.
* Ranking ties follow the order of the instrument list. With fewer than 4
  currencies that have a rate difference, nothing is held.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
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
# +1 when the foreign currency is the base (X_USD), -1 when the dollar is (USD_X).
SIGN = {pair: (-1.0 if pair.startswith("USD_") else 1.0) for pair in PAIRS}
THRESHOLD = 0.001  # 0.10 percentage points, as a fraction
TOLERANCE = 1e-9
MIN_FOR_MEDIAN = 5
PER_SIDE = 2
LEG_WEIGHT = 0.50


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "M"
    lookback = 30
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.carry_history is None or not self._is_expansive(ctx):
            return {}

        # Each currency's rate minus the US rate on the decision date.
        spread = {
            pair: SIGN[pair] * float(ctx.carry[pair])
            for pair in PAIRS
            if pair in ctx.carry and math.isfinite(ctx.carry[pair])
        }
        if len(spread) < 2 * PER_SIDE:
            return {}

        # sorted() is stable, so ties keep the instrument order.
        ranked = sorted(spread, key=lambda pair: -spread[pair])
        target = {pair: SIGN[pair] * LEG_WEIGHT for pair in ranked[:PER_SIDE]}
        target.update({pair: -SIGN[pair] * LEG_WEIGHT for pair in ranked[-PER_SIDE:]})
        return target

    def _is_expansive(self, ctx: Context) -> bool:
        """True if the latest detected monthly US rate change was a cut."""
        history = ctx.carry_history.reindex(columns=PAIRS)
        if ctx.date not in history.index:
            today = pd.DataFrame([dict(ctx.carry)], index=[ctx.date]).reindex(columns=PAIRS)
            history = pd.concat([history, today])

        changes = history.astype(float).mul(pd.Series(SIGN), axis=1).diff()
        us_daily = -changes.median(axis=1)
        us_daily = us_daily.where(changes.count(axis=1) >= MIN_FOR_MEDIAN, 0.0)
        us_monthly = us_daily.groupby(us_daily.index.to_period("M")).sum()

        moves = us_monthly[us_monthly.abs() >= THRESHOLD - TOLERANCE]
        return len(moves) > 0 and float(moves.iloc[-1]) < 0.0

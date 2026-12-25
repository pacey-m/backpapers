"""G10 carry basket with a volatility-spike exit.

Paper: Tse, Y. and Zhao, L. (2011), "The relationship between currency carry
trades and U.S. stocks", Journal of Futures Markets. doi:10.1002/fut.20516

Rules (meta.json "rules"):
1. Universe: the nine USD pairs listed in instruments. For each currency C,
   define its carry as C's interest rate minus the USD interest rate, using the
   pair's annual interest-rate difference supplied by the engine. For pairs
   quoted as USD_XXX the currency carry is the negative of the pair difference.
   For XXX_USD pairs it is the pair difference.
2. On each weekly decision date (last session of the week), rank the nine
   currencies by carry. Target: long the top 3 currencies and short the bottom 3
   against USD, each leg 1/3 of NAV, so gross exposure is 2. To go long a
   currency, take a long position in XXX_USD or a short position in USD_XXX. To
   go short a currency, do the opposite.
3. Volatility-spike filter: build a daily return series of the basket with the
   current weights applied to the past 300 weekdays of pair returns (spot
   returns only). Compute its 20-day realized volatility and the median of that
   20-day volatility over the last 250 days.
4. If the 20-day volatility exceeds 1.5 times that median, set all weights to 0
   (flat) for the week. Otherwise hold the carry weights above. Re-evaluate
   every week.
5. Expected to be flat roughly 10-20% of the time. Uninvested capital earns
   nothing.

Implementation notes
* Currency carry comes from ctx.carry: +carry["XXX_USD"] or -carry["USD_XXX"].
  If any of the nine pairs is missing from ctx.carry, the strategy holds nothing.
* Ties in the carry ranking are broken by pair name (deterministic).
* "Each leg 1/3 of NAV" is read as each of the six selected currencies getting
  a weight of 1/3 in absolute value (3 longs + 3 shorts = gross 2), the only
  reading consistent with "gross exposure is 2".
* The basket's historical return series applies today's (constant) pair weights
  to the daily spot returns of the pairs in the window (lookback = 300 weekdays).
  Realized volatility is the rolling 20-day standard deviation of those returns
  (annualisation is irrelevant for the ratio test). The baseline is the median of
  the last 250 values of that rolling volatility, which includes today's.
* Following the extraction notes, the filter is skipped (carry weights held) when
  fewer than 270 daily basket returns are available.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    "AUD_USD",
    "NZD_USD",
    "EUR_USD",
    "GBP_USD",
    "USD_JPY",
    "USD_CHF",
    "USD_CAD",
    "USD_NOK",
    "USD_SEK",
]
N_LEG = 3
LEG_WEIGHT = 1.0 / 3.0
VOL_WINDOW = 20
BASELINE_DAYS = 250
SPIKE_MULT = 1.5
MIN_HISTORY = 270


def _currency_sign(pair: str) -> float:
    """+1 if the non-USD currency is the base (XXX_USD), -1 if it is the quote (USD_XXX)."""
    return 1.0 if pair.endswith("_USD") else -1.0


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "W"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if any(p not in ctx.carry for p in PAIRS):
            return {}

        # Currency carry versus USD.
        carry = {p: _currency_sign(p) * float(ctx.carry[p]) for p in PAIRS}
        if any(not np.isfinite(c) for c in carry.values()):
            return {}

        ranked = sorted(PAIRS, key=lambda p: (-carry[p], p))
        longs = ranked[:N_LEG]
        shorts = ranked[-N_LEG:]

        target = {p: 0.0 for p in PAIRS}
        for p in longs:
            target[p] = _currency_sign(p) * LEG_WEIGHT
        for p in shorts:
            target[p] = -_currency_sign(p) * LEG_WEIGHT

        # Volatility-spike filter on the basket's spot-return history.
        rets = prices[PAIRS].pct_change().iloc[1:].dropna()
        if len(rets) < MIN_HISTORY:
            return target

        w = np.array([target[p] for p in PAIRS], dtype=float)
        basket = pd.Series(rets.to_numpy() @ w, index=rets.index)
        vol = basket.rolling(VOL_WINDOW).std().dropna()
        if len(vol) == 0:
            return target
        current = float(vol.iloc[-1])
        median = float(vol.iloc[-BASELINE_DAYS:].median())
        if np.isfinite(current) and np.isfinite(median) and current > SPIKE_MULT * median:
            return {p: 0.0 for p in PAIRS}
        return target

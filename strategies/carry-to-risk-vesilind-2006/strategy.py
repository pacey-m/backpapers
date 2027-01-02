"""G10 carry-to-risk: four best pairs out of fourteen.

Paper: Vesilind, A. (2006), "The profitability of simple trading strategies
exploiting the forward premium bias in foreign exchange markets and the time
premium in yield curves", Eesti Pank Working Paper Series 4/2006.
doi:10.23656/25045520/42006/0090

Rules (meta.json "rules"):
1. The candidate set is fourteen currency pairs: EUR_USD, USD_JPY, USD_SEK,
   USD_CAD, GBP_USD, USD_NOK, AUD_USD, USD_CHF, NZD_USD, EUR_JPY, EUR_SEK,
   EUR_GBP, EUR_NOK and EUR_CHF. Signals are computed on the last session of
   each month.
2. For each pair, the carry is the annual interest rate of the base currency
   minus that of the quote currency, as known on the decision date.
3. For each pair, the risk is the standard deviation of daily percentage changes
   of the exchange rate over the past 12 months (the latest 260 daily returns up
   to and including the decision date), annualised by multiplying by the square
   root of 260 (our choice of day count).
4. The carry-to-risk ratio is the carry divided by the annualised volatility.
   Rank the fourteen pairs by the absolute value of the ratio (our choice, since
   a pair can be held in either direction) and select the four largest. Ties are
   broken by the order of the list in rule 1 (our choice).
5. For each selected pair, buy the higher-yielding currency against the
   lower-yielding one: go long the pair if the carry is positive and short it if
   the carry is negative.
6. Each of the four positions has the same size, 25% of NAV in absolute value,
   for a gross exposure of 100%. The other ten pairs have zero weight.
7. Positions are held for one month, until the next month-end signal replaces
   them. There are no profit targets or stop-losses.

Implementation notes
* 260 returns need 261 prices. The volatility is the sample standard deviation
  (ddof=1).
* A pair with missing carry, fewer than 260 valid returns or zero volatility is
  skipped. If fewer than four pairs remain, each still gets 25%.
* A selected pair with exactly zero carry gets zero weight.
* Weights are in each pair's own quoting convention (+0.25 on USD_JPY is long
  USD, short JPY). Pairs sharing a currency are separate positions, with no
  netting or caps.
* The engine's one forced initial decision, before OOS_START, need not be a
  month-end; the signal is computed the same way from the data known then.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_DAYS = 260
ANNUAL_DAYS = 260
PAIRS_HELD = 4
POSITION_SIZE = 0.25


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "USD_JPY", "USD_SEK", "USD_CAD", "GBP_USD", "USD_NOK", "AUD_USD",
        "USD_CHF", "NZD_USD", "EUR_JPY", "EUR_SEK", "EUR_GBP", "EUR_NOK", "EUR_CHF",
    ]
    rebalance = "M"
    lookback = RETURN_DAYS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        candidates: list[tuple[float, int, str, float]] = []
        for order, pair in enumerate(self.universe):
            carry = ctx.carry.get(pair)
            if carry is None or not math.isfinite(carry):
                continue
            returns = prices[pair].iloc[-(RETURN_DAYS + 1):].pct_change().iloc[1:]
            if len(returns) < RETURN_DAYS or returns.isna().any():
                continue
            vol = float(returns.std(ddof=1)) * math.sqrt(ANNUAL_DAYS)
            if not math.isfinite(vol) or vol <= 0.0:
                continue
            ratio = float(carry) / vol
            candidates.append((-abs(ratio), order, pair, float(carry)))

        target = {pair: 0.0 for pair in self.universe}
        for _, _, pair, carry in sorted(candidates)[:PAIRS_HELD]:
            if carry > 0.0:
                target[pair] = POSITION_SIZE
            elif carry < 0.0:
                target[pair] = -POSITION_SIZE
        return target

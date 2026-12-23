"""G10 currency carry plus momentum composite.

Paper: Sialm, C. and Zhu, Q. (2024), "Currency Management by International
Fixed-Income Mutual Funds", The Journal of Finance. doi:10.1111/jofi.13381
(The paper studies how funds hedge currencies. This standalone long-short
strategy is our own construction from the paper's carry and momentum motives.)

Rules (meta.json "rules"):
1. Universe: nine currencies against USD (EUR, GBP, AUD, NZD, JPY, CHF, CAD,
   NOK, SEK), traded through the listed pairs. For each currency, define its
   USD-orientation as long the currency vs USD: long the pair if the currency
   is the base (EUR_USD, GBP_USD, AUD_USD, NZD_USD), short the pair if the
   currency is the quote (USD_JPY, USD_CHF, USD_CAD, USD_NOK, USD_SEK).
2. At each month-end session, for each currency compute carry = the
   currency's interest rate minus the USD rate. This is the engine's pair
   interest-rate difference, taken with a positive sign for EUR_USD, GBP_USD,
   AUD_USD and NZD_USD and with the sign flipped for the USD_xxx pairs.
3. Compute momentum = the currency's return vs USD over the last 260 weekdays
   (about 12 months), using the pair price and flipping the sign for the
   USD_xxx pairs.
4. Rank the nine currencies by carry and, separately, by momentum (higher =
   better rank), then average the two ranks into a composite score.
5. Go long the 3 currencies with the highest composite score and short the 3
   with the lowest, each at 0.25 of NAV in USD-oriented terms. The three
   middle currencies get weight 0. Gross exposure is 1.5.
6. Translate each currency weight into a pair weight: the same sign for
   base-currency pairs, the opposite sign for USD_xxx pairs.
7. Hold until the next month-end rebalance.

Implementation notes
* Momentum is the simple pair return p[t] / p[t-260] - 1 over 260 weekdays,
  which needs 261 rows. For USD_xxx pairs that return is negated, as rule 3
  says.
* Ties are broken by pair order (the order of ``universe``). Ranks use
  method="first", so of two tied values the earlier pair gets the lower rank.
  The composite is then sorted with a stable sort, so ties there also keep
  pair order.
* If there are fewer than 261 rows, a missing price, or a missing carry for
  any pair, the strategy holds nothing (all weights 0).
* rebalance = "M": the engine calls weights only at month-ends. The one
  forced initial decision, which is not a month-end, uses the same rules on
  the latest data.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_DAYS = 260
N_SIDE = 3
WEIGHT = 0.25
BASE_PAIRS = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD"]
QUOTE_PAIRS = ["USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]


class Strategy(BaseStrategy):
    universe = BASE_PAIRS + QUOTE_PAIRS
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        if len(prices) < MOM_DAYS + 1:
            return flat
        if any(t not in ctx.carry for t in self.universe):
            return flat

        orient = pd.Series(
            [1.0 if t in BASE_PAIRS else -1.0 for t in self.universe],
            index=self.universe,
        )
        now = prices[self.universe].iloc[-1]
        past = prices[self.universe].iloc[-(MOM_DAYS + 1)]
        if now.isna().any() or past.isna().any() or (past <= 0).any():
            return flat

        carry = pd.Series([float(ctx.carry[t]) for t in self.universe], index=self.universe) * orient
        momentum = (now / past - 1.0) * orient
        if carry.isna().any() or momentum.isna().any():
            return flat

        composite = (carry.rank(method="first") + momentum.rank(method="first")) / 2.0
        ordered = composite.sort_values(ascending=False, kind="stable").index.tolist()
        longs, shorts = ordered[:N_SIDE], ordered[-N_SIDE:]

        out = dict(flat)
        for t in longs:
            out[t] = float(WEIGHT * orient[t])
        for t in shorts:
            out[t] = float(-WEIGHT * orient[t])
        return out

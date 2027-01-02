"""High dollar beta currencies timed by the average forward discount.

Paper: Verdelhan, A. (2018), "The Share of Systematic Variation in Bilateral
Exchange Rates", The Journal of Finance 73(1), 375-418. doi:10.1111/jofi.12587

Rules (meta.json "rules"):
1. Universe: EUR, GBP, AUD, NZD, JPY, CHF, CAD, NOK and SEK against the US
   dollar. For each currency c, s_c is the log of units of c per dollar (minus
   the log price for XXX_USD pairs, the log price for USD_XXX pairs), and d_c is
   the interest rate of c minus the US dollar rate.
2. Decide at the last session of each month. Use month-end closes: the monthly
   change of currency c is the change in s_c from one month-end to the next, so a
   positive value means c fell against the dollar.
3. Build two factors separately for each currency i, always leaving i out. The
   dollar factor of a month is the equal-weighted average change of the other
   eight currencies. The carry factor is the average change of the two of those
   eight with the highest d at the previous month-end minus the average change of
   the two with the lowest d (two per side is our choice).
4. For each currency i, run an OLS regression over the last 60 monthly changes,
   ending with the month just completed. The dependent variable is the change of
   i. The regressors are a constant, d_i at the previous month-end, that d_i
   times the carry factor, the carry factor and the dollar factor. The
   coefficient on the dollar factor is the currency's dollar beta.
5. Rank the nine currencies by dollar beta. The high-beta portfolio is the two
   currencies with the largest betas, standing for the top one of the paper's six
   portfolios (two currencies is our choice). The other seven currencies are not
   held.
6. Compute the average forward discount as the equal-weighted mean of d_c over
   all nine currencies on the decision date. The direction is +1 (long foreign
   currencies, short the dollar) if it is positive and -1 (short foreign
   currencies, long the dollar) otherwise.
7. Until the next month-end, give each of the two high-beta currencies an
   exposure against the dollar of direction times 0.5 (equal weights; total gross
   exposure of 100% is our choice of scale). A long currency exposure is a
   positive weight on XXX_USD and a negative weight on USD_XXX. All other pairs
   have zero weight.

Implementation notes
* ctx.carry is r(base) - r(quote), so d_c is the carry for XXX_USD pairs and
  minus the carry for USD_XXX pairs.
* Month-end closes and rate differences are the last available values of each
  calendar month in the window. The decision date is the latest "month-end"
  (the engine's forced first decision is not one; the latest close stands in).
* Ties in rate or beta rankings are broken by the order of the universe.
* All pairs are set to zero if fewer than 61 month-ends are available or a price
  or rate that the rules need is missing.
* lookback = 1340 weekdays always covers 61 month-ends (60 monthly changes).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

REGRESSION_MONTHS = 60
CARRY_SIDE = 2
HELD = 2
EXPOSURE = 0.5


class Strategy(BaseStrategy):
    universe = ["EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD", "USD_JPY",
                "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK"]
    rebalance = "M"
    lookback = 1340

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {pair: 0.0 for pair in self.universe}
        if ctx.carry_history is None or any(pair not in ctx.carry for pair in self.universe):
            return flat

        # +1 where the foreign currency is the base (XXX_USD), -1 where it is the quote.
        sign = np.array([1.0 if pair.endswith("_USD") else -1.0 for pair in self.universe])

        months = prices.index.to_period("M")
        month_close = prices[self.universe].groupby(months).last()
        rates = ctx.carry_history.reindex(index=prices.index, columns=self.universe)
        month_rate = rates.groupby(months).last()
        if len(month_close) < REGRESSION_MONTHS + 1:
            return flat

        close = month_close.iloc[-(REGRESSION_MONTHS + 1):].to_numpy(dtype=float)
        diff = month_rate.iloc[-(REGRESSION_MONTHS + 1):].to_numpy(dtype=float) * sign
        today = np.array([ctx.carry[pair] for pair in self.universe], dtype=float) * sign
        # diff[:-1] holds the rate differences at the month-end before each change.
        previous = diff[:-1]
        if not (np.isfinite(close).all() and np.isfinite(previous).all() and np.isfinite(today).all()):
            return flat

        change = np.diff(-sign * np.log(close), axis=0)
        betas = np.array([self._dollar_beta(i, change, previous) for i in range(len(self.universe))])

        direction = 1.0 if float(today.mean()) > 0.0 else -1.0
        high_beta = np.argsort(-betas, kind="stable")[:HELD]
        for i in high_beta:
            flat[self.universe[i]] = float(direction * EXPOSURE * sign[i])
        return flat

    def _dollar_beta(self, i: int, change: np.ndarray, previous: np.ndarray) -> float:
        others = np.delete(np.arange(change.shape[1]), i)
        other_change = change[:, others]
        dollar = other_change.mean(axis=1)

        order = np.argsort(previous[:, others], axis=1, kind="stable")
        ranked = np.take_along_axis(other_change, order, axis=1)
        carry = ranked[:, -CARRY_SIDE:].mean(axis=1) - ranked[:, :CARRY_SIDE].mean(axis=1)

        own_rate = previous[:, i]
        design = np.column_stack([np.ones(len(dollar)), own_rate, own_rate * carry, carry, dollar])
        coefficients = np.linalg.lstsq(design, change[:, i], rcond=None)[0]
        return float(coefficients[-1])

"""FX liquidity risk premium: long-short G10 currencies by liquidity beta.

Paper: Abankwa, S. and Blenman, L. P. (2021), "Measuring liquidity risk effects
on carry trades across currencies and regimes", Journal of Multinational
Financial Management. doi:10.1016/j.mulfin.2021.100683

Rules (meta.json "rules"):
1. Universe: the nine G10 currencies against the US dollar (EUR, GBP, AUD, NZD,
   JPY, CHF, CAD, NOK, SEK). For each, build the dollar value S of one unit of
   the currency: the pair's close for EUR_USD, GBP_USD, AUD_USD and NZD_USD, and
   1 divided by the close for USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK.
2. Decide on the last session of each month, using the latest 526 daily closes
   up to and including that date (525 daily returns).
3. Daily illiquidity proxy: the equal-weighted average, across the nine
   currencies, of the absolute daily log change of S.
4. Split the 525 daily returns into 105 consecutive, non-overlapping blocks of 5
   sessions, the last block ending on the decision date. For each block, compute
   the average daily illiquidity proxy and each currency's 5-session simple
   return of S (spot only).
5. Liquidity innovation: fit by ordinary least squares, on the 104 pairs of
   consecutive blocks, illiquidity(k) = a + b * illiquidity(k-1) + e(k). The
   liquidity factor L(k) is minus the residual e(k), so a positive value means
   liquidity was better than expected.
6. Market factor: in each block, the equal-weighted average of the nine currency
   returns (the dollar factor).
7. For each currency, regress its 104 block returns (blocks 2 to 105) on a
   constant, the market factor and L. The coefficient on L is its liquidity beta.
8. Rank the currencies by liquidity beta. Go long the three with the highest
   beta, +1/3 of NAV in each currency, and short the three with the lowest (most
   negative) beta, -1/3 of NAV in each. The middle three get zero weight. Gross
   exposure is 2.
9. Convert to pair weights: for pairs quoted as XXX_USD the pair weight equals
   the currency weight; for USD_XXX pairs the pair weight is the negative of the
   currency weight.
10. Hold until the next month-end. If fewer than 526 closes are available, hold
    no positions.

Implementation notes
* A block return is S[end] / S[start] - 1, where start is the close just before
  the block's first daily return.
* Gaps of up to 5 sessions are forward-filled. A currency still missing a value
  in the 526 rows is dropped from the ranking and from both cross-sectional
  averages. With fewer than 6 currencies left, nothing is held.
* Ties in beta are broken by the instrument order in the universe.
* The interest-rate differential is not used in the signal.
* The engine's forced initial decision is not a month-end; the last block then
  ends on that decision date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_CLOSES = 526
BLOCK = 5
N_BLOCKS = 105
MAX_GAP = 5
N_SIDE = 3
MIN_CURRENCIES = 2 * N_SIDE
SIDE_WEIGHT = 1.0 / 3.0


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
    lookback = N_CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {pair: 0.0 for pair in self.universe}
        if len(prices) < N_CLOSES:
            return flat

        window = prices.ffill(limit=MAX_GAP).iloc[-N_CLOSES:]
        pairs = [p for p in self.universe
                 if p in window.columns and window[p].notna().all()]
        if len(pairs) < MIN_CURRENCIES:
            return flat

        # Dollar value of one unit of each foreign currency.
        closes = window[pairs].to_numpy(dtype=float)
        inverted = np.array([p.startswith("USD_") for p in pairs])
        spot = np.where(inverted, 1.0 / closes, closes)

        # Block-average illiquidity and 5-session currency returns.
        daily_illiq = np.abs(np.diff(np.log(spot), axis=0)).mean(axis=1)
        illiq = daily_illiq.reshape(N_BLOCKS, BLOCK).mean(axis=1)
        block_ends = spot[::BLOCK]
        returns = block_ends[1:] / block_ends[:-1] - 1.0

        # Liquidity factor: minus the AR(1) residual (blocks 2 to 105).
        ar_x = np.column_stack([np.ones(N_BLOCKS - 1), illiq[:-1]])
        ar_coef = np.linalg.lstsq(ar_x, illiq[1:], rcond=None)[0]
        liquidity = -(illiq[1:] - ar_x @ ar_coef)

        # Liquidity betas, controlling for the dollar factor.
        market = returns.mean(axis=1)[1:]
        factors = np.column_stack([np.ones(N_BLOCKS - 1), market, liquidity])
        coefs = np.linalg.lstsq(factors, returns[1:], rcond=None)[0]
        beta = {pair: float(coefs[2, i]) for i, pair in enumerate(pairs)}

        # Stable sort: ties keep the universe order.
        ranked = sorted(pairs, key=lambda p: -beta[p])
        target = dict(flat)
        for pair in ranked[:N_SIDE]:
            target[pair] = -SIDE_WEIGHT if pair.startswith("USD_") else SIDE_WEIGHT
        for pair in ranked[-N_SIDE:]:
            target[pair] = SIDE_WEIGHT if pair.startswith("USD_") else -SIDE_WEIGHT
        return target

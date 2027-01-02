"""Diversified FX carry across all G10 currency pairs, run at constant risk.

Paper: Lempérière, Y., Deremble, C., Nguyen, T. T., Seager, P., Potters, M. and
Bouchaud, J. P. (2017), "Risk Premia: Asymmetric Tail Risks and Excess Returns",
Quantitative Finance 17(1), 1-14. doi:10.1080/14697688.2016.1183035 (arXiv:1409.7720)

Rules (meta.json "rules"):
1. Universe and timing: ten currencies (USD, EUR, JPY, GBP, CHF, CAD, AUD, NZD,
   NOK, SEK), which form 45 distinct pairs. Positions are recomputed on every
   forex session (daily).
2. Signal: on each decision date, give every non-USD currency its annual interest
   rate minus the US dollar rate, taken from the rate difference of its dollar
   pair (sign flipped for USD_XXX pairs). The US dollar's value is 0. The two
   currencies of each pair are ordered by these values.
3. Bare portfolio: in each of the 45 pairs be long the higher-rate currency and
   short the lower-rate one, each pair with the same notional of 1/45. A pair
   with equal rates gets nothing. The net weight of a currency is therefore
   (number of currencies with a lower rate minus number with a higher rate) / 45.
4. Implementation: trade the net currency weights through the nine dollar pairs.
   An XXX_USD pair gets the weight of XXX; a USD_XXX pair gets minus the weight
   of XXX. The dollar leg follows automatically.
5. Constant risk: compute the bare portfolio's daily returns (previous session's
   pair weights times today's pair price change plus the pair's rate difference
   / 260). Estimate its volatility as the exponential moving average with a
   20-session span of the absolute daily returns, up to the decision date, times
   sqrt(pi/2) times sqrt(260). Multiply all bare weights by 5% divided by this
   estimate. If the sum of absolute weights would exceed 2, scale all weights
   down to 2.

Implementation notes
* The whole history of bare weights and returns is rebuilt on every call from
  the prices and ctx.carry_history (expanding = True), so no state is kept.
* The return of session t uses the weights formed at t-1, the price change from
  t-1 to t and the rate difference of session t / 260.
* A currency without a price or a rate on a date is left out of that date's
  ranking, and the per-pair notional is 1 / (number of pairs among the available
  currencies).
* Nothing is held until at least 20 bare returns exist.
* Rate values are rounded to 10 decimals so that equal rates compare as equal.
* The moving average is pandas' ewm(span=20) with its default weighting.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

PAIRS = [
    "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
    "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
]
# +1 where the foreign currency is the base (XXX_USD), -1 where USD is (USD_XXX).
SIGNS = np.array([1.0 if pair.endswith("_USD") else -1.0 for pair in PAIRS])
DAYS_PER_YEAR = 260
VOL_SPAN = 20
MIN_RETURNS = 20
TARGET_VOL = 0.05
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = list(PAIRS)
    rebalance = "D"
    lookback = MIN_RETURNS + 1
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {pair: 0.0 for pair in PAIRS}
        if ctx.carry_history is None or len(prices) <= MIN_RETURNS:
            return flat

        px = prices[PAIRS].to_numpy(dtype=float)
        carry = ctx.carry_history.reindex(index=prices.index, columns=PAIRS).to_numpy(dtype=float, copy=True)
        carry[-1] = [ctx.carry.get(pair, np.nan) for pair in PAIRS]

        # Each currency's rate relative to USD (column 0 is USD itself, always 0).
        available = np.isfinite(px) & np.isfinite(carry)
        relative = np.where(available, np.round(carry * SIGNS, 10), np.nan)
        values = np.column_stack([np.zeros(len(px)), relative])

        # Net score: currencies with a lower rate minus currencies with a higher one.
        score = np.nan_to_num(np.sign(values[:, :, None] - values[:, None, :])).sum(axis=2)
        count = np.isfinite(values).sum(axis=1)
        n_pairs = count * (count - 1) / 2.0
        currency_weights = score / np.maximum(n_pairs, 1.0)[:, None]
        bare = currency_weights[:, 1:] * SIGNS

        # Daily returns of the bare portfolio: weights of t-1, price change and carry of t.
        pair_returns = px[1:] / px[:-1] - 1.0 + carry[1:] / DAYS_PER_YEAR
        returns = np.nansum(bare[:-1] * pair_returns, axis=1)
        returns = returns[n_pairs[:-1] > 0]
        if len(returns) < MIN_RETURNS:
            return flat

        mean_abs = float(pd.Series(np.abs(returns)).ewm(span=VOL_SPAN).mean().iloc[-1])
        vol = mean_abs * math.sqrt(math.pi / 2.0) * math.sqrt(DAYS_PER_YEAR)
        if not math.isfinite(vol) or vol <= 0.0:
            return flat

        target = bare[-1] * (TARGET_VOL / vol)
        gross = float(np.abs(target).sum())
        if gross > MAX_GROSS:
            target = target * (MAX_GROSS / gross)
        return {pair: float(weight) for pair, weight in zip(PAIRS, target)}

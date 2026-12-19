"""G10 currency carry with a high-volatility gate.

Paper: Tse, Y. and Zhao, L. (2011), "The relationship between currency carry
trades and U.S. stocks", Journal of Futures Markets. doi:10.1002/fut.20516
(The paper is an empirical study; this trading rule is our own derivation.)

Rules (meta.json "rules"):
1. Universe: AUD_USD, NZD_USD, GBP_USD, EUR_USD, USD_JPY, USD_CHF, USD_CAD,
   USD_NOK, USD_SEK. Decide on the last weekday session of each week.
2. For each pair, read the annual interest-rate difference (base minus quote).
   Define each non-USD currency's carry versus USD as that difference when it
   is the base, and minus that difference when it is the quote (USD_xxx pairs).
3. Rank the nine currencies by carry. The target portfolio is long the top 3
   currencies and short the bottom 3. To go long a currency in a USD_xxx pair,
   take a short position in the pair, and vice versa. Each of the six positions
   has weight 1/6 in absolute value (gross exposure 1).
4. Gate: compute the daily returns of the hypothetical basket (the same
   long-short weights, held with the latest weights) over the past 700
   sessions. Compute its 20-weekday realised volatility. If the current 20-day
   volatility exceeds the 75th percentile of the rolling 20-day volatility over
   the available history (at least 250 sessions), hold all weights at 0
   (flat). Otherwise hold the carry weights.
5. Expect the strategy to be flat roughly 25% of the time. No cash interest is
   assumed.

Implementation notes
* Carry comes from ctx.carry (r(base) - r(quote), known on the decision date).
  If any pair is missing from ctx.carry, the strategy holds nothing.
* Ties in carry are broken deterministically by pair name.
* The basket return series applies the current carry weights to the historical
  daily pair returns (spot price changes only), as rule 4 says ("held with the
  latest weights").
* lookback = 701 rows gives 700 daily returns. Rows with any missing return
  are dropped. The 75th percentile is taken over all available rolling 20-day
  volatilities (sample std, current value included, linear interpolation). If
  fewer than 250 daily returns are available, the gate is not applied and the
  carry weights are held.
* The computation is vectorised in numpy (sliding windows) for speed; carry is
  read from ctx.carry once per pair.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

N_LEG = 3
LEG_WEIGHT = 1.0 / 6.0
RETURN_WINDOW = 700
VOL_WINDOW = 20
GATE_QUANTILE = 0.75
MIN_HISTORY = 250

UNIVERSE = [
    "AUD_USD", "NZD_USD", "GBP_USD", "EUR_USD",
    "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
]


class Strategy(BaseStrategy):
    universe = list(UNIVERSE)
    rebalance = "W"
    lookback = RETURN_WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        raw = {}
        for p in UNIVERSE:
            v = ctx.carry.get(p)
            if v is None:
                return {}
            v = float(v)
            if not np.isfinite(v):
                return {}
            raw[p] = v

        # Currency carry vs USD and the pair sign for a long currency position.
        sign = {p: (-1.0 if p.startswith("USD_") else 1.0) for p in UNIVERSE}
        carry = {p: sign[p] * raw[p] for p in UNIVERSE}

        ranked = sorted(UNIVERSE, key=lambda p: (-carry[p], p))
        longs = ranked[:N_LEG]
        shorts = ranked[-N_LEG:]

        pair_w = {p: 0.0 for p in UNIVERSE}
        for p in longs:
            pair_w[p] = sign[p] * LEG_WEIGHT
        for p in shorts:
            pair_w[p] = -sign[p] * LEG_WEIGHT

        # Gate: realised volatility of the hypothetical basket.
        px = prices[UNIVERSE].to_numpy(dtype=float, copy=True)
        if px.shape[0] < 2:
            return pair_w
        rets = px[1:] / px[:-1] - 1.0
        rets = rets[np.isfinite(rets).all(axis=1)]
        rets = rets[-RETURN_WINDOW:]
        if rets.shape[0] < MIN_HISTORY:
            return pair_w

        w = np.array([pair_w[p] for p in UNIVERSE], dtype=float)
        basket = rets @ w
        if basket.shape[0] < VOL_WINDOW:
            return pair_w
        windows = np.lib.stride_tricks.sliding_window_view(basket, VOL_WINDOW)
        vol = windows.std(axis=1, ddof=1)

        current = float(vol[-1])
        threshold = float(np.quantile(vol, GATE_QUANTILE))
        if current > threshold:
            return {p: 0.0 for p in UNIVERSE}
        return pair_w

"""G10 FX carry with a funding-stress filter.

Paper: Banti, C. and Phylaktis, K. (2012), "FX market illiquidity and funding
liquidity constraints", working paper (Bank of Canada conference).
https://www.bankofcanada.ca/wp-content/uploads/2012/11/Kate_Phylaktis.pdf
(The paper is an empirical liquidity study. The trading rule below is the
Backpapers derivation described in meta.json.)

Rules (meta.json "rules"):
1. Each weekly decision date (last session of the week), compute for each of the
   nine currencies its annual interest-rate difference against USD, read from
   each pair's rate difference. For X_USD pairs use the difference as given
   (r_X - r_USD). For USD_X pairs use the negative of the given difference.
2. Rank the nine currencies by this carry. The top 3 are long candidates and the
   bottom 3 are short candidates.
3. Stress measure: take the equal-weighted average of the absolute daily returns
   of the nine pairs, then compute its mean over the last 20 sessions. Compare
   this with its distribution over the previous ~500 sessions available. If it
   is above the 80th percentile of that history, the regime is 'stress'.
4. If the regime is not stress: for X_USD pairs, long currency X means a +0.25
   weight in the pair, and short currency X means -0.25. For USD_X pairs the
   signs are reversed. This gives 3 longs and 3 shorts of 0.25 each, so gross
   exposure is 1.5.
5. If the regime is stress, set all weights to 0 (flat). Stress is expected in
   roughly 20% of weeks.
6. Hold the weights until the next weekly decision.

Implementation notes
* Carry comes from ctx.carry (r(base) - r(quote), known on the decision date).
  If any of the nine pairs is missing or non-finite, the strategy holds nothing.
* Currencies are sorted by carry (highest first), ties broken alphabetically by
  currency code; the first 3 are longs and the last 3 are shorts.
* Stress: daily returns of each pair (spot prices), absolute, averaged across the
  pairs that day; a rolling 20-session mean of that series. The current value is
  the latest rolling mean; the history is the previous 500 rolling means (or as
  many as the window holds). "Above the 80th percentile" means strictly greater
  than the linear-interpolated 0.8 quantile of that history.
* Following the extraction notes, if fewer than 250 history values are available
  the filter is not applied (trade the carry portfolio).
* lookback = 521 sessions: 520 daily returns give 501 rolling 20-day means, i.e.
  the current one plus 500 previous ones.
* Weights are re-sent each week (rebalance "W"), so they are held between
  decisions and drift with prices, as the engine does.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# currency -> (pair, sign): weight on pair = sign * position in the currency
PAIRS = {
    "EUR": ("EUR_USD", 1.0),
    "GBP": ("GBP_USD", 1.0),
    "AUD": ("AUD_USD", 1.0),
    "NZD": ("NZD_USD", 1.0),
    "JPY": ("USD_JPY", -1.0),
    "CHF": ("USD_CHF", -1.0),
    "CAD": ("USD_CAD", -1.0),
    "NOK": ("USD_NOK", -1.0),
    "SEK": ("USD_SEK", -1.0),
}
N_SIDE = 3
LEG = 0.25
VOL_WINDOW = 20
HISTORY = 500
MIN_HISTORY = 250
PCTL = 0.80


class Strategy(BaseStrategy):
    universe = [
        "EUR_USD", "GBP_USD", "AUD_USD", "NZD_USD",
        "USD_JPY", "USD_CHF", "USD_CAD", "USD_NOK", "USD_SEK",
    ]
    rebalance = "W"
    lookback = 521

    def _stress(self, prices: pd.DataFrame) -> bool:
        rets = prices[self.universe].pct_change(fill_method=None).iloc[1:]
        avg_abs = rets.abs().mean(axis=1, skipna=True)
        rolling = avg_abs.rolling(VOL_WINDOW).mean().dropna()
        if len(rolling) < 1:
            return False
        current = float(rolling.iloc[-1])
        history = rolling.iloc[:-1].iloc[-HISTORY:].to_numpy(dtype=float)
        history = history[np.isfinite(history)]
        if len(history) < MIN_HISTORY or not math.isfinite(current):
            return False
        return current > float(np.quantile(history, PCTL))

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        carry: dict[str, float] = {}
        for ccy, (pair, sign) in PAIRS.items():
            value = ctx.carry.get(pair)
            if value is None or not math.isfinite(float(value)):
                return {}
            carry[ccy] = sign * float(value)

        if self._stress(prices):
            return {t: 0.0 for t in self.universe}

        ranked = sorted(carry, key=lambda c: (-carry[c], c))
        out = {t: 0.0 for t in self.universe}
        for ccy in ranked[:N_SIDE]:
            pair, sign = PAIRS[ccy]
            out[pair] = float(sign * LEG)
        for ccy in ranked[-N_SIDE:]:
            pair, sign = PAIRS[ccy]
            out[pair] = float(-sign * LEG)
        return out

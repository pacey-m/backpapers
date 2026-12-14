"""Category momentum with fast reversal on crypto perpetual proxies.

Paper: Tarantelli, F. (2026), "A Two-Level Category Momentum and Fast-Reversal
Strategy for Hyperliquid Perpetuals", Zenodo. doi:10.5281/zenodo.25014451

Rules (meta.json "rules"):
1. Universe: the 17 coins listed in instruments, split into three fixed
   categories. A = payments/legacy: BTC, LTC, BCH, XRP, XLM, DOGE.
   B = platforms/infrastructure: ETH, ADA, EOS, TRX, NEO, ETC, BNB, LINK.
   C = privacy: XMR, DASH, ZEC.
2. Decide every day (UTC close). Compute each coin's 30-day log return and its
   1-day log return.
3. Category momentum score = equal-weighted mean of the 30-day log returns of
   the category's coins. Long category = highest score, short category =
   lowest score. The middle category is not traded.
4. Reversal filter within the long category: keep only coins whose 1-day
   return is at or below the category median (recent dippers). Within the
   short category: keep only coins whose 1-day return is at or above the
   category median (recent risers). With an odd number of coins the median
   coin is kept.
5. Inside each side, weight the kept coins by inverse 20-day daily-return
   volatility, normalised to sum to 1. This replaces hierarchical risk parity.
6. Target weights: +0.5 total on the long side and -0.5 total on the short
   side, so gross exposure is 1 and the portfolio is dollar-neutral. All other
   coins get 0.
7. Trade at the next session's close; no stops.

Implementation notes
* Crypto calendar: one row per UTC day. lookback = 31 rows gives the 30-day
  log return (close today vs 30 days earlier) and 30 daily returns, of which
  the last 20 give the volatility.
* "20-day daily-return volatility" is the sample standard deviation of the
  last 20 daily log returns; it is floored at 1e-8 to avoid division by zero.
* A coin needs prices on the latest row, the row 30 days back and the 20-day
  window to count (the engine normally guarantees this). A category with fewer
  than 2 valid coins is skipped for ranking; with fewer than 2 ranked
  categories, or if all scores are equal, the portfolio is flat. Score ties
  are broken by category name. A side with no kept coins is held at zero.
* The median of the category's 1-day returns is the pandas median (the mean of
  the two middle values for an even count).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

CATEGORIES = {
    "A": ["BTC-USD", "LTC-USD", "BCH-USD", "XRP-USD", "XLM-USD", "DOGE-USD"],
    "B": ["ETH-USD", "ADA-USD", "EOS-USD", "TRX-USD", "NEO-USD", "ETC-USD",
          "BNB-USD", "LINK-USD"],
    "C": ["XMR-USD", "DASH-USD", "ZEC-USD"],
}
MOM_DAYS = 30
VOL_DAYS = 20
SIDE_GROSS = 0.5
MIN_COINS = 2
VOL_FLOOR = 1e-8


def _inverse_vol(coins: list[str], vol: pd.Series) -> dict[str, float]:
    inv = {c: 1.0 / max(float(vol[c]), VOL_FLOOR) for c in coins}
    total = sum(inv.values())
    return {c: v / total for c, v in inv.items()}


class Strategy(BaseStrategy):
    universe = [c for coins in CATEGORIES.values() for c in coins]
    rebalance = "D"
    lookback = MOM_DAYS + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < MOM_DAYS + 1:
            return out
        logp = np.log(prices)
        mom = logp.iloc[-1] - logp.iloc[-1 - MOM_DAYS]
        daily = logp.diff()
        ret1 = daily.iloc[-1]
        vol = daily.iloc[-VOL_DAYS:].std()

        valid = {}
        for name, coins in CATEGORIES.items():
            ok = [c for c in coins
                  if np.isfinite(mom[c]) and np.isfinite(ret1[c]) and np.isfinite(vol[c])]
            if len(ok) >= MIN_COINS:
                valid[name] = ok
        if len(valid) < 2:
            return out

        scores = {name: float(mom[coins].mean()) for name, coins in valid.items()}
        ranked = sorted(scores, key=lambda n: (-scores[n], n))
        long_cat, short_cat = ranked[0], ranked[-1]
        if scores[long_cat] == scores[short_cat]:
            return out

        long_coins = valid[long_cat]
        med_long = float(ret1[long_coins].median())
        kept_long = [c for c in long_coins if ret1[c] <= med_long]

        short_coins = valid[short_cat]
        med_short = float(ret1[short_coins].median())
        kept_short = [c for c in short_coins if ret1[c] >= med_short]

        if kept_long:
            for c, w in _inverse_vol(kept_long, vol).items():
                out[c] = float(SIDE_GROSS * w)
        if kept_short:
            for c, w in _inverse_vol(kept_short, vol).items():
                out[c] = float(-SIDE_GROSS * w)
        return out

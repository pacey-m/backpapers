"""Lo-MacKinlay cross-sectional contrarian on large cryptocurrencies.

Paper: Chowdhury, S. S. H. and Sharmin, R. (2026), "Momentum and Contrarian
Returns in Cryptocurrency Investments", Journal of Accounting and Finance in
Emerging Economies 12(4). doi:10.26710/jafee.v12i4.4193

Rules (meta.json "rules"):
1. Universe: the 17 listed crypto pairs. On each weekly decision date (last
   session of the week, UTC), use only coins with a valid close now and 7 days
   ago.
2. Compute each coin's simple return over the last 7 calendar days
   (close_t / close_{t-7} - 1).
3. Compute the equal-weighted average return of the available coins, r_m.
4. Raw weight for coin i = -(r_i - r_m) (Lo-MacKinlay contrarian weights):
   losers are long, winners are short.
5. Scale all raw weights so the sum of absolute weights equals 1.0 (net exposure
   is about 0, since the raw weights sum to zero). No cash interest is assumed.
6. Hold until the next weekly rebalance, then recompute. Always in the market,
   dollar-neutral long-short.

Implementation notes
* Crypto runs on the 24/7 calendar: one row per UTC day, so "7 days ago" is
  7 rows back, and the weekly decision is Sunday (rebalance "W"). The engine's
  forced first decision may fall on another weekday; the same rule applies.
* A coin is used only if both closes are finite and the old close is positive.
  Coins not used get weight 0.
* The extraction notes mention holding nothing with fewer than 5 coins; that is
  not in meta.rules, so it is not applied. Only the degenerate cases are
  handled: fewer than 2 usable coins, or all returns equal (zero deviations),
  hold nothing. In practice the engine starts the backtest only once every coin
  has history, so all 17 are normally available.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HORIZON_DAYS = 7
GROSS = 1.0


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD", "ETH-USD", "XRP-USD", "LTC-USD", "BCH-USD", "ADA-USD",
        "XLM-USD", "EOS-USD", "TRX-USD", "XMR-USD", "DASH-USD", "ETC-USD",
        "NEO-USD", "ZEC-USD", "DOGE-USD", "BNB-USD", "LINK-USD",
    ]
    rebalance = "W"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: 0.0 for t in self.universe}
        if len(prices) < HORIZON_DAYS + 1:
            return out
        now = prices.iloc[-1]
        past = prices.iloc[-1 - HORIZON_DAYS]
        valid = np.isfinite(now) & np.isfinite(past) & (past > 0)
        if int(valid.sum()) < 2:
            return out
        ret = now[valid] / past[valid] - 1.0
        raw = -(ret - ret.mean())
        gross = float(raw.abs().sum())
        if not np.isfinite(gross) or gross <= 0.0:
            return out
        scaled = raw * (GROSS / gross)
        for t, w in scaled.items():
            out[t] = float(w)
        return out

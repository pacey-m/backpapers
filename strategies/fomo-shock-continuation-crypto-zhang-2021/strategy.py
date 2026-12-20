"""FOMO positive-shock continuation on Bitcoin, Ethereum and Dogecoin.

Paper: Zhang, S. and Mani, G. (2021), "Popular cryptoassets (Bitcoin, Ethereum,
and Dogecoin), Gold, and their relationships: volatility and correlation
modeling", Data Science and Management. doi:10.1016/j.dsm.2021.11.001
(The paper gives no trading rule; this shock-continuation rule is our own
derivation from its asymmetric-volatility / FOMO finding.)

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, DOGE-USD. Decide every day (UTC calendar-day
   closes).
2. For each coin, compute the daily simple return series and the standard
   deviation of daily returns over the previous 30 days, excluding the current
   day.
3. A coin has a positive shock on day t if its return on day t is greater than
   2 times that standard deviation.
4. A coin is held long if a positive shock occurred on any of the last 5 days
   (day t and the 4 days before it); otherwise its weight is 0.
5. Each held coin gets a weight of 1/3 of NAV, so the maximum gross exposure
   is 1. Unheld slices stay in cash. No shorts, no leverage.
6. Expected time out of the market is large, since shocks are rare: most days
   are probably flat for most coins.

Implementation notes
* r_t = close_t / close_{t-1} - 1; sd_t = sample standard deviation (ddof=1,
  the pandas default) of r over days t-30..t-1. A shock needs all 30 previous
  returns; with a missing return or standard deviation there is no shock.
* Checking day t-4 needs returns back to t-34, i.e. 36 prices; lookback = 40.
* Entry/exit style: a coin that should be held and is not yet held is bought
  at 1/3 of NAV; a coin that should be held and already is gets ``None`` (kept
  as is, drifting with its price, no daily re-sizing to exactly 1/3 and no
  trading cost); a coin whose 5-day window holds no shock is set to 0.
  "Weight 1/3" is therefore read as the size at entry.
* Signals use daily (UTC) closes only.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 30
SHOCK_MULT = 2.0
HOLD_DAYS = 5
SLICE = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "DOGE-USD"]
    rebalance = "D"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        rets = prices.pct_change()
        sd_prev = rets.rolling(VOL_WINDOW).std().shift(1)
        shock = (rets > SHOCK_MULT * sd_prev).fillna(False)
        recent = shock.iloc[-HOLD_DAYS:].any()

        out: dict[str, float | None] = {}
        for t in self.universe:
            want = bool(recent.get(t, False))
            held = ctx.holdings.get(t, 0.0) > 0.0
            if want:
                out[t] = None if held else SLICE
            else:
                out[t] = 0.0
        return out

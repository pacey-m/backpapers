"""Moving-average rule gate crypto swing basket.

Paper: Le, M. Q. (2026), "Evidence-Gated Self-Improvement in a Production
Crypto Swing-Trading System: Rule Gates, Gradient Boosting, and an LLM
Council", SSRN. doi:10.2139/ssrn.7690438

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD, XRP-USD, LTC-USD, ADA-USD, XLM-USD, TRX-USD,
   DOGE-USD, LINK-USD, BNB-USD. Each coin has a fixed slice of 10% of NAV.
2. Decide daily on UTC daily closes. Compute the 10-day SMA and the 30-day SMA
   of the close (including the current day) for each coin.
3. A coin's gate is open when its close is above its 10-day SMA and its 10-day
   SMA is above its 30-day SMA.
4. Target weight is +10% for each coin with an open gate and 0 otherwise. No
   shorts. The rest is held in cash, so gross exposure is at most 100%.
5. A coin without 30 days of history gets weight 0.
6. Expected to be out of the market (fully in cash) a substantial share of the
   time, with partial exposure often.

Implementation notes
* Crypto calendar: one row per UTC day, so the SMAs are 10 and 30 calendar-day
  averages of the daily closes, the current close included.
* A coin needs 30 non-missing closes in the window; otherwise its gate is
  treated as closed (weight 0).
* The gate is treated as an entry/exit signal: a coin is bought at a 10% slice
  when its gate opens and sold when it closes. While a held coin's gate stays
  open its position is kept as it is (value None), so it drifts with its price
  instead of being traded back to exactly 10% every day. This is our reading of
  "fixed slice": the 10% is set at entry, avoiding daily rebalancing costs.
* Gross exposure: ten slices of 10% at entry; drift of held positions can move
  the total slightly, well within the engine's limit.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SHORT_SMA = 10
LONG_SMA = 30
SLICE = 0.10


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD",
        "ETH-USD",
        "XRP-USD",
        "LTC-USD",
        "ADA-USD",
        "XLM-USD",
        "TRX-USD",
        "DOGE-USD",
        "LINK-USD",
        "BNB-USD",
    ]
    rebalance = "D"
    lookback = 40

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        out: dict[str, float | None] = {}
        for t in self.universe:
            closes = prices[t].dropna() if t in prices.columns else pd.Series(dtype=float)
            gate_open = False
            if len(closes) >= LONG_SMA:
                close = float(closes.iloc[-1])
                sma_short = float(closes.iloc[-SHORT_SMA:].mean())
                sma_long = float(closes.iloc[-LONG_SMA:].mean())
                gate_open = close > sma_short and sma_short > sma_long
            held = ctx.holdings.get(t, 0.0) != 0.0
            if gate_open:
                out[t] = None if held else SLICE
            else:
                out[t] = 0.0
        return out

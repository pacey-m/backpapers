"""200-day moving-average band rule on US equity index futures.

Paper: Metghalchi, M., Marcucci, J. and Chang, Y.-H. (2011), "Are moving
average trading rules profitable? Evidence from the European stock markets",
Applied Economics. doi:10.1080/00036846.2010.543084

Rules (meta.json "rules"):
1. For each future, build a price series by compounding its daily returns from
   the back-adjusted series, then compute the 200-session simple moving average
   (SMA) of that series. Use only returns, ratios and moving averages, never
   price levels.
2. Run the rule daily on each future's close. Define the band ratio as
   close / SMA200 - 1.
3. Entry: if the future is flat and close > SMA200 * 1.01, go long that future.
4. Exit: if the future is long and close < SMA200 * 0.99, go flat. Between those
   two thresholds keep the previous position ('no change'). Start flat.
5. Never short.
6. Each future has a 25% notional weight when long and 0 when flat. Gross
   exposure is at most 100%, and the unused capital stays in cash earning
   nothing.
7. Expected to be flat on a given future roughly 20-30% of the time.

Implementation notes
* The compounded series starts at 100 on the first priced row of the window and
  is 100 * cumprod(1 + daily return). Close and SMA200 are both taken from it,
  so the band ratio does not depend on the back-adjustment's price level.
* The current position is read from ctx.holdings (long if its weight is > 0),
  so the strategy starts flat and keeps no state of its own.
* A future needs 200 priced sessions before it can trade; until then it gets
  no signal and stays as it is (flat at the start).
* On entry the weight is set to 0.25. A held long position is kept with
  "no change" (None) while no exit fires, so it drifts with its price and is
  not rebalanced back to 25% every day. On a day when no entry or exit fires
  on any future, the method returns None.
* Rule 7 is descriptive (an expectation) and is not implemented.
* Signals use daily settlement closes only.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_LEN = 200
UPPER = 1.01
LOWER = 0.99
WEIGHT = 0.25


class Strategy(BaseStrategy):
    universe = ["ES=F", "NQ=F", "YM=F", "RTY=F"]
    rebalance = "D"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        out: dict[str, float | None] = {}
        changed = False
        for t in self.universe:
            held = ctx.holdings.get(t, 0.0) > 0.0
            out[t] = None
            if t not in prices.columns:
                continue
            series = prices[t].dropna()
            if len(series) < SMA_LEN:
                continue
            rets = series.pct_change().fillna(0.0)
            level = 100.0 * (1.0 + rets).cumprod()
            sma = float(level.iloc[-SMA_LEN:].mean())
            close = float(level.iloc[-1])
            if not (math.isfinite(sma) and math.isfinite(close)) or sma <= 0.0:
                continue
            if not held and close > sma * UPPER:
                out[t] = WEIGHT
                changed = True
            elif held and close < sma * LOWER:
                out[t] = 0.0
                changed = True
        return out if changed else None

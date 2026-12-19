"""10-day SMA cross long/short on BRIC country ETFs.

Paper: Chong, T. T.-L., Cheng, S. H.-S. and Wong, E. N.-Y. (2010), "A Comparison
of Stock Market Efficiency of the BRIC Countries", Technology and Investment
1(4), 235-238. doi:10.4236/ti.2010.14029

Rules (meta.json "rules"):
1. Universe: EWZ, INDA, FXI. Each ETF gets an independent position of +1/3 of
   NAV (long), -1/3 (short), or 0 before the first signal.
2. Each day compute the 10-day simple moving average (SMA10) of the close,
   including today's close.
3. Buy signal: yesterday's close was at or below yesterday's SMA10 and today's
   close is above today's SMA10. Go long (+1/3).
4. Sell signal: yesterday's close was at or above yesterday's SMA10 and today's
   close is below today's SMA10. Go short (-1/3).
5. Between signals, return no change: the position is held until the opposite
   signal. Consecutive same-direction signals do not add to the position.
6. On the first decision date, set the position to long if close > SMA10,
   otherwise short.
7. Weights are never leveraged above 1/3 per ETF, so gross exposure is at most 1.
   Uninvested cash earns nothing.

Implementation notes
* No state is kept on the strategy: the current position is read from
  ``ctx.holdings`` (its sign gives long or short). The extraction note's
  suggestion to store per-ticker state and re-send stored weights is not used;
  instead, rule 5 is followed literally by returning ``None`` (keep) for a
  ticker on days without a cross that changes its direction. Held positions
  therefore drift with price between signals and are not rebalanced to 1/3.
* Rule 6 ("first decision") is read as: whenever an ETF has no position in
  ``ctx.holdings``, it is opened long if close > SMA10, otherwise short.
* Ties (close == SMA10 today) produce no signal, as in rules 3-4.
* A buy signal while already long, or a sell signal while already short, keeps
  the position unchanged (no adding, no rebalancing).
* lookback = 20 sessions comfortably covers today's and yesterday's SMA10.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

SMA_DAYS = 10
SLICE = 1.0 / 3.0


class Strategy(BaseStrategy):
    universe = ["EWZ", "INDA", "FXI"]
    rebalance = "D"
    lookback = 20

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None]:
        sma = prices.rolling(SMA_DAYS).mean()
        out: dict[str, float | None] = {}
        for t in self.universe:
            close, prev_close = float(prices[t].iloc[-1]), float(prices[t].iloc[-2])
            avg, prev_avg = float(sma[t].iloc[-1]), float(sma[t].iloc[-2])
            held = float(ctx.holdings.get(t, 0.0))

            if held == 0.0:
                # First decision (no position yet): long if above SMA10, else short.
                if math.isnan(close) or math.isnan(avg):
                    out[t] = None
                else:
                    out[t] = SLICE if close > avg else -SLICE
                continue

            if any(math.isnan(x) for x in (close, prev_close, avg, prev_avg)):
                out[t] = None
                continue

            buy = prev_close <= prev_avg and close > avg
            sell = prev_close >= prev_avg and close < avg
            if buy and held < 0.0:
                out[t] = SLICE
            elif sell and held > 0.0:
                out[t] = -SLICE
            else:
                out[t] = None
        return out

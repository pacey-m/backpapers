"""Business-cycle switch: stock picking in booms, market timing in recessions.

Paper: Kacperczyk, M. T., Van Nieuwerburgh, S. and Veldkamp, L. (2014),
"Time-Varying Fund Manager Skill", The Journal of Finance. doi:10.1111/jofi.12084
(The paper is about mutual fund skill; this is a loose price-based proxy.)

Rules (meta.json "rules"):
1. Decide at each month-end using SPY and S&P 500 member closes available on
   that date.
2. Regime: boom if SPY close is above its 200-session simple moving average;
   otherwise recession/bust.
3. Boom: rank the current S&P 500 members by momentum, the return from 252
   sessions ago to 21 sessions ago (12-1 months). Skip stocks with
   insufficient history.
4. Boom: go long the top quintile in equal weights summing to +0.5, and short
   the bottom quintile in equal weights summing to -0.5 (dollar-neutral,
   gross 1.0). SPY weight 0.
5. Bust: hold no individual stocks. Market timing leg: if SPY is also below
   its 50-session simple moving average, hold SPY at weight -0.5; otherwise
   hold 0 (cash).
6. Expected to be in the bust regime roughly 20-25% of the time. Uninvested
   capital stays in cash earning nothing.

Implementation notes
* The last row of ``prices`` is the decision date t. Momentum is
  close[t-21] / close[t-252] - 1, i.e. iloc[-22] / iloc[-253] - 1. A stock is
  valid only if both closes are finite and positive; others are skipped.
* SMAs are means of the last 200 (resp. 50) SPY closes, including t.
* Quintile size is floor(valid names / 5). Ties are broken by ticker so the
  ranking is deterministic.
* Following the extraction notes, if fewer than 50 stocks have a valid
  momentum in the boom regime, the book holds cash (never triggers in
  practice with ~500 members; it only guards degenerate data).
* The engine's forced first decision is not a month-end; the rule is applied
  to the latest close there as well.
* lookback = 300 sessions (253 are needed for the 12-1 momentum).
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
LONG_SMA = 200
SHORT_SMA = 50
MOM_START = 252   # sessions ago
MOM_END = 21      # sessions ago
QUINTILE = 5
SIDE_WEIGHT = 0.5
BUST_SHORT = -0.5
MIN_NAMES = 50


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        spy = prices[MARKET].dropna()
        close = float(spy.iloc[-1])
        sma_long = float(spy.iloc[-LONG_SMA:].mean())
        sma_short = float(spy.iloc[-SHORT_SMA:].mean())

        if not close > sma_long:
            # Bust: no stocks; short SPY only if also below its 50-session SMA.
            return {MARKET: BUST_SHORT if close < sma_short else 0.0}

        # Boom: 12-1 momentum long-short quintiles, SPY at 0.
        out: dict[str, float] = {MARKET: 0.0}
        if len(prices) < MOM_START + 1:
            return out
        stocks = prices.drop(columns=[MARKET])
        past = stocks.iloc[-(MOM_START + 1)]
        recent = stocks.iloc[-(MOM_END + 1)]
        valid = past.notna() & recent.notna() & (past > 0) & (recent > 0)
        mom = (recent[valid] / past[valid] - 1.0)
        mom = mom[mom.map(lambda x: math.isfinite(float(x)))]
        if len(mom) < MIN_NAMES:
            return out
        n = len(mom) // QUINTILE
        if n == 0:
            return out

        table = pd.DataFrame({"ticker": mom.index.astype(str), "mom": mom.to_numpy(dtype=float)})
        top = table.sort_values(["mom", "ticker"], ascending=[False, True]).iloc[:n]["ticker"]
        bottom = table.sort_values(["mom", "ticker"], ascending=[True, True]).iloc[:n]["ticker"]

        w = SIDE_WEIGHT / n
        for t in top:
            out[str(t)] = w
        for t in bottom:
            out[str(t)] = -w
        return out

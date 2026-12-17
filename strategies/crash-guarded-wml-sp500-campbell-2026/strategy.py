"""Crash-guarded winners-minus-losers momentum on S&P 500 stocks.

Paper: Campbell, G., Fan, M., Liu, J. and Zheng, L. (2026), "The Changing
Anatomy of Momentum Crashes: Over 150 Years of UK Evidence", SSRN working
paper. doi:10.2139/ssrn.7832319

Rules (meta.json "rules"):
1. Universe: members of the S&P 500 on each decision date. Decide on the last
   session of each month.
2. For each stock with at least 253 sessions of valid history, compute the
   formation return as close[t-21] / close[t-252] - 1. This is roughly
   12-month momentum skipping the latest month.
3. Compute the market state as SPY close[t] / close[t-252] - 1. If it is below
   0 (bear state), set all weights to 0 and hold cash.
4. Otherwise rank stocks by formation return. Go long the top decile with
   equal weights summing to +1.0, and short the bottom decile with equal
   weights summing to -1.0 (gross exposure 2.0).
5. SPY always has weight 0. Hold until the next month-end rebalance. The
   strategy is expected to be in cash roughly 20-25% of months.

Implementation notes
* Positional offsets on the price window, t being the last row:
  close[t] = iloc[-1], close[t-21] = iloc[-22], close[t-252] = iloc[-253].
* "At least 253 sessions of valid history" is read as: the stock's last 253
  closes in the window are all present (no NaN) and positive. Other stocks
  are skipped.
* Decile size is floor(N / 10), at least 1, where N is the number of eligible
  stocks. Ties in formation return are broken by ticker so the result is
  deterministic. With fewer than 2 eligible stocks the strategy holds cash.
* SPY is a signal only and always gets weight 0. If SPY lacks the 253 closes
  needed for the market state, the strategy holds cash.
* The engine's forced first decision is not a month-end; the same rules are
  applied to the latest close there.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
HISTORY = 253   # sessions needed: t-252 .. t
SKIP = 21       # formation ends at t-21
FORMATION = 252 # formation starts at t-252
DECILE = 10
LEG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {MARKET: 0.0}
        if len(prices) < HISTORY or MARKET not in prices.columns:
            return cash

        # Market state: SPY 12-month return.
        spy = prices[MARKET]
        spy_now, spy_then = spy.iloc[-1], spy.iloc[-1 - FORMATION]
        if pd.isna(spy_now) or pd.isna(spy_then) or spy_then <= 0:
            return cash
        if spy_now / spy_then - 1.0 < 0.0:
            return cash

        # Eligible stocks: 253 valid, positive closes in the window.
        window = prices.drop(columns=[MARKET]).iloc[-HISTORY:]
        valid = window.notna().all() & (window > 0).all()
        stocks = window.loc[:, valid]
        n = stocks.shape[1]
        if n < 2:
            return cash

        formation = stocks.iloc[-1 - SKIP] / stocks.iloc[-1 - FORMATION] - 1.0
        ranked = (
            pd.DataFrame({"ticker": formation.index, "ret": formation.to_numpy()})
            .sort_values(["ret", "ticker"], ascending=[False, True], kind="mergesort")
        )
        k = max(n // DECILE, 1)
        winners = list(ranked["ticker"].iloc[:k])
        losers = list(ranked["ticker"].iloc[-k:])

        out: dict[str, float] = {MARKET: 0.0}
        for t in winners:
            out[str(t)] = LEG_WEIGHT / k
        for t in losers:
            out[str(t)] = -LEG_WEIGHT / k
        return out

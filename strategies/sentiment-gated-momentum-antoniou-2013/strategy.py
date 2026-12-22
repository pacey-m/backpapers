"""Momentum only under optimism (sentiment-gated winners-minus-losers).

Paper: Antoniou, C., Doukas, J. A. and Subrahmanyam, A. (2013), "Cognitive
Dissonance, Sentiment, and Momentum", Journal of Financial and Quantitative
Analysis 48(1), 245-275. doi:10.1017/s0022109012000592

Rules (meta.json "rules"):
1. Decide at each month-end session using the S&P 500 members on that date.
2. Sentiment proxy: optimistic if the ^VIX close on the decision date is below
   the median of ^VIX closes over the previous 500 sessions (or all available
   history if shorter, at least 250 sessions). Otherwise pessimistic.
3. Momentum signal: for each member with a complete price history, compute the
   return from 252 sessions ago to 21 sessions ago (12-1 momentum, skipping the
   latest month).
4. If optimistic: rank stocks by momentum. Go long the top decile with equal
   weights summing to +0.5 and short the bottom decile with equal weights
   summing to -0.5 (gross exposure 1.0).
5. If pessimistic: hold no positions (all cash, zero weights).
6. ^VIX always has weight 0. Hold the portfolio until the next month-end
   decision. Trades execute at the next session's close.

Implementation notes
* Index-universe prices start in 2016, so lookback is capped at 500 sessions.
  The "previous" VIX history is every row before the decision date in the
  window (up to 499 sessions here), which the rule allows as "all available
  history if shorter". With fewer than 250 previous valid VIX closes, stay flat.
* Optimism uses the strict condition VIX close < median.
* "Complete price history" = no NaN (and positive prices) over the last 253
  rows, which span 252 sessions ago through today. Momentum is
  close[t-21] / close[t-252] - 1.
* Decile size = floor(number of valid stocks / 10). With fewer than 50 valid
  stocks the strategy goes flat. Ties in momentum are broken by ticker.
* The engine's forced first decision is not a month-end; it is treated like
  any other decision.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

VIX = "^VIX"
VIX_WINDOW = 500
VIX_MIN_HISTORY = 250
MOM_LONG = 252
MOM_SKIP = 21
MIN_STOCKS = 50
SIDE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "^VIX"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if VIX not in prices.columns:
            return {}
        vix = prices[VIX]
        vix_now = vix.iloc[-1]
        history = vix.iloc[:-1].dropna().iloc[-VIX_WINDOW:]
        if pd.isna(vix_now) or len(history) < VIX_MIN_HISTORY:
            return {}
        if not float(vix_now) < float(history.median()):
            return {}  # pessimistic: all cash

        if len(prices) < MOM_LONG + 1:
            return {}
        stocks = prices.drop(columns=[VIX]).iloc[-(MOM_LONG + 1):]
        complete = stocks.notna().all() & (stocks > 0).all()
        stocks = stocks.loc[:, complete]
        if stocks.shape[1] < MIN_STOCKS:
            return {}

        mom = stocks.iloc[-(MOM_SKIP + 1)] / stocks.iloc[0] - 1.0
        table = pd.DataFrame({"mom": mom.astype(float), "ticker": mom.index.astype(str)})
        table = table.sort_values(["mom", "ticker"], ascending=[False, True])
        n = len(table) // 10
        if n < 1:
            return {}

        longs = list(table["ticker"].iloc[:n])
        shorts = list(table["ticker"].iloc[-n:])
        out: dict[str, float] = {t: SIDE_WEIGHT / n for t in longs}
        out.update({t: -SIDE_WEIGHT / n for t in shorts})
        return out

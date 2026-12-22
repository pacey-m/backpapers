"""Price-signal composite long-short (proxy for ML return prediction).

Paper: Gu, S., Kelly, B. and Xiu, D. (2020), "Empirical Asset Pricing via
Machine Learning", Review of Financial Studies 33(5), 2223-2273.
doi:10.1093/rfs/hhaa009

Rules (meta.json "rules"):
1. Decision date: last session of each month. Universe: the S&P 500 members on
   that date. Skip stocks with fewer than 253 sessions of price history.
2. For each stock compute four signals from adjusted closes.
   mom = P(t-21)/P(t-252) - 1 (12-1 month momentum).
   rev = P(t)/P(t-21) - 1 (1-month return).
   vol = standard deviation of daily returns over the last 60 sessions.
   maxr = maximum daily return over the last 21 sessions.
3. Convert each signal to a cross-sectional percentile rank in [0,1] among
   eligible stocks. Composite score = mean of rank(mom), 1 - rank(rev),
   1 - rank(vol) and 1 - rank(maxr).
4. Go long the top decile by composite score at equal weight, with a total of
   +0.5. Go short the bottom decile at equal weight, with a total of -0.5.
   Gross exposure is 1.0 and all other stocks get zero weight.
5. Rebalance fully each month-end, so each position is held to the next
   month-end.

Implementation notes
* P(t-k) is the close k rows before the decision date's row (iloc[-1-k]).
* "253 sessions of price history" is read as: the last 253 rows of the window
  are all priced (no NaN, strictly positive). Other stocks are skipped. Stocks
  whose signals are not finite are dropped as well.
* Daily returns are close-to-close simple returns; vol uses the sample standard
  deviation (ddof=1) of the last 60 returns.
* Ranks use pandas rank(pct=True) (average method for ties), so they lie in
  (0, 1].
* If fewer than 50 stocks are eligible, the portfolio is flat (all weights 0).
* Decile size n = max(1, round(N/10)) with Python's round (half to even).
* Ties in the composite score are broken by ticker (alphabetical) so the
  selection is deterministic.
* The engine's forced first decision is not a month-end; the rules are applied
  there unchanged.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 253        # rows needed: P(t) back to P(t-252)
SKIP = 21            # skip-month / 1-month return horizon
MOM_LAG = 252
VOL_WINDOW = 60
MAX_WINDOW = 21
MIN_STOCKS = 50
SIDE_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < HISTORY:
            return {}
        window = prices.iloc[-HISTORY:]
        eligible = window.notna().all() & (window > 0).all()
        px = window.loc[:, eligible]
        if px.shape[1] < MIN_STOCKS:
            return {}

        rets = px / px.shift(1) - 1.0
        mom = px.iloc[-1 - SKIP] / px.iloc[-1 - MOM_LAG] - 1.0
        rev = px.iloc[-1] / px.iloc[-1 - SKIP] - 1.0
        vol = rets.iloc[-VOL_WINDOW:].std()
        maxr = rets.iloc[-MAX_WINDOW:].max()

        signals = pd.DataFrame({"mom": mom, "rev": rev, "vol": vol, "maxr": maxr})
        signals = signals.replace([np.inf, -np.inf], np.nan).dropna()
        n_stocks = len(signals)
        if n_stocks < MIN_STOCKS:
            return {}

        ranks = signals.rank(pct=True)
        score = (ranks["mom"] + (1.0 - ranks["rev"])
                 + (1.0 - ranks["vol"]) + (1.0 - ranks["maxr"])) / 4.0

        table = pd.DataFrame({"score": score.to_numpy(), "ticker": score.index.astype(str)})
        n = max(1, int(round(n_stocks / 10)))
        longs = table.sort_values(["score", "ticker"], ascending=[False, True])["ticker"].iloc[:n]
        shorts = table.sort_values(["score", "ticker"], ascending=[True, True])["ticker"].iloc[:n]

        out: dict[str, float] = {}
        for t in shorts:
            out[str(t)] = -SIDE_GROSS / n
        for t in longs:
            out[str(t)] = SIDE_GROSS / n
        return out

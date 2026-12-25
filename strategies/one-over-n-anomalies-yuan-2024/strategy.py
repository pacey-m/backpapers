"""Equal weighting combined with price anomalies (market-hedged).

Paper: Yuan, M. and Zhou, G. (2024), "Why Naive 1/N Diversification Is Not So
Naive, and How to Beat It?", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109023001175

Rules (meta.json "rules"):
1. At each month-end, take the S&P 500 members on that date that have a complete
   set of the last 253 daily closes (today and the 252 sessions before it). Call
   their number N. If N is below 100, hold nothing.
2. Set n = floor(N / 10). This is the number of stocks in each leg of every
   anomaly portfolio.
3. Momentum: score each stock by close[t-21] / close[t-252] - 1. Go long the n
   highest scores and short the n lowest.
4. Short-term reversal: score each stock by close[t] / close[t-21] - 1. Go long
   the n lowest scores and short the n highest.
5. Low volatility: score each stock by the standard deviation of its last 252
   daily simple returns. Go long the n lowest and short the n highest.
6. In each anomaly portfolio, every long stock has weight +1/n and every short
   stock -1/n, so each side totals 100%.
7. The composite anomaly weight of a stock is the simple average of its weights
   in the three anomaly portfolios (a stock not selected in one counts as 0
   there).
8. Each stock's final weight is 0.5 * (1/N) + 0.5 * (composite anomaly weight).
9. Hold SPY at -0.5 to offset the market exposure of the 50% equal-weighted
   basket.
10. Stocks outside the eligible set get zero weight. Uninvested cash earns
    nothing. Total gross exposure is at most 2. Positions are reset at every
    month-end.

Implementation notes
* t is the decision date. SPY is the hedge only: it is excluded from the ranking
  and from N. If SPY has no price on the date, nothing is held.
* Scores are sorted with tickers in alphabetical order and a stable sort, so
  ties are broken by ticker name and the two legs of an anomaly never overlap.
* The three anomaly positions are netted per stock before the 0.5 scaling.
* Gross exposure cannot exceed 2 by construction (at most 0.5 from the equal
  weighted basket, 1.0 from the composite and 0.5 from SPY), so no rescaling.
* The engine's forced initial decision is not a month-end; the same rules apply.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
HEDGE_WEIGHT = -0.5
CLOSES = 253          # today and the 252 sessions before it
SKIP = 21             # sessions in the reversal window, skipped by momentum
MIN_STOCKS = 100
DECILES = 10
ANOMALIES = 3
BASKET_SHARE = 0.5
ANOMALY_SHARE = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < CLOSES or HEDGE not in prices.columns:
            return {}
        window = prices.iloc[-CLOSES:]
        if pd.isna(window[HEDGE].iloc[-1]):
            return {}

        stocks = sorted(t for t in window.columns if t != HEDGE)
        complete = window[stocks].notna().all()
        eligible = [t for t in stocks if complete[t]]
        count = len(eligible)
        if count < MIN_STOCKS:
            return {}
        leg = count // DECILES

        closes = window[eligible]
        now = closes.iloc[-1]
        month_ago = closes.iloc[-1 - SKIP]
        year_ago = closes.iloc[0]

        momentum = month_ago / year_ago - 1.0
        reversal = now / month_ago - 1.0
        volatility = closes.pct_change().iloc[1:].std()

        # +1 for each long selection, -1 for each short selection.
        votes = pd.Series(0.0, index=eligible)
        for score, long_high in ((momentum, True), (reversal, False), (volatility, False)):
            ranked = score.sort_values(kind="stable").index
            lowest = ranked[:leg]
            highest = ranked[-leg:]
            longs, shorts = (highest, lowest) if long_high else (lowest, highest)
            votes.loc[longs] += 1.0
            votes.loc[shorts] -= 1.0

        composite = votes / (ANOMALIES * leg)
        final = BASKET_SHARE / count + ANOMALY_SHARE * composite

        target = {t: float(final[t]) for t in eligible}
        target[HEDGE] = HEDGE_WEIGHT
        return target

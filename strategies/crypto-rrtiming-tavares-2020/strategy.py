"""Reward-to-risk timing across cryptocurrencies.

Paper: Tavares, R. de S., Caldeira, J. F. and Raimundo Junior, G. de S. (2020),
"It's all in the timing again: simple active portfolio strategies that
outperform naive diversification in the cryptocurrency market", Applied
Economics Letters. doi:10.1080/13504851.2020.1859446

Rules (meta.json "rules"):
1. The universe is fifteen crypto pairs: BTC, ETH, XRP, LTC, BCH, ADA, XLM, EOS,
   TRX, XMR, DASH, ETC, ZEC, DOGE and BNB, all against USD.
2. Decide at the close of the last UTC calendar day of each month.
3. A coin is eligible if it has a valid close on the decision date and on each of
   the 30 preceding calendar days (31 closes, giving 30 daily simple returns).
4. For each eligible coin, compute the mean m of those 30 daily returns and their
   sample variance v (divisor 29).
5. Give each eligible coin a score of max(m, 0) / v. A coin with a zero or
   negative mean, or a zero or undefined variance, scores 0.
6. The weight of each coin is its score divided by the sum of all scores, so the
   portfolio is long-only and fully invested with total weight 1. The tuning
   exponent on the reward-to-risk ratio is 1 and there is no cap on single
   weights.
7. If every score is 0 (or no coin is eligible), hold only cash (all weights 0).
8. Hold until the next month-end decision. The rule is expected to be fully in
   cash mainly during broad crypto bear markets, perhaps around a quarter of
   months (an expectation, not a measured figure).

Implementation notes
* The window is the 31 calendar days ending on the decision date. Missing prices
  are not forward-filled: a coin with any missing (or non-positive) close in the
  window is not eligible.
* The engine's one forced initial decision, before the backtest starts, is not a
  month-end. The same rule is applied there to the 31 days ending on that date.
* Every instrument gets a weight (0 where not held), so old positions are closed.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_DAYS = 30
CLOSES_NEEDED = RETURN_DAYS + 1


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD",
        "ETH-USD",
        "XRP-USD",
        "LTC-USD",
        "BCH-USD",
        "ADA-USD",
        "XLM-USD",
        "EOS-USD",
        "TRX-USD",
        "XMR-USD",
        "DASH-USD",
        "ETC-USD",
        "ZEC-USD",
        "DOGE-USD",
        "BNB-USD",
    ]
    rebalance = "M"
    lookback = CLOSES_NEEDED

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        days = pd.date_range(end=prices.index[-1], periods=CLOSES_NEEDED, freq="D")
        window = prices.reindex(days)

        scores: dict[str, float] = {}
        for ticker in self.universe:
            if ticker not in window.columns:
                continue
            closes = window[ticker]
            if not bool((closes > 0.0).all()):
                continue
            returns = (closes / closes.shift(1) - 1.0).iloc[1:]
            mean = float(returns.mean())
            variance = float(returns.var(ddof=1))
            if not (math.isfinite(mean) and math.isfinite(variance)):
                continue
            if mean <= 0.0 or variance <= 0.0:
                continue
            score = mean / variance
            if math.isfinite(score):
                scores[ticker] = score

        total = sum(scores.values())
        if not scores or total <= 0.0:
            return {ticker: 0.0 for ticker in self.universe}
        return {ticker: scores.get(ticker, 0.0) / total for ticker in self.universe}

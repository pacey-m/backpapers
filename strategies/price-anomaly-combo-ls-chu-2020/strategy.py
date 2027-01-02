"""Combined price-based anomaly long-short on S&P 500 stocks.

Paper: Chu, Y., Hirshleifer, D. A. and Ma, L. (2020), "The Causal Effect of
Limits to Arbitrage on Asset Pricing Anomalies", The Journal of Finance.
doi:10.1111/jofi.12947

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time). Decide on
   the last session of each month.
2. Signals from daily adjusted closes, computed per stock:
   (a) momentum = return from t-252 to t-21 sessions (skip the latest month);
   (b) short-term reversal = minus the return over the last 21 sessions;
   (c) low volatility = minus the standard deviation of daily returns over the
       last 252 sessions;
   (d) 52-week-high proximity = close divided by the maximum close over the
       last 252 sessions.
3. Require at least 253 sessions of history; drop stocks with missing data in
   the window.
4. For each signal, cross-sectionally rank the stocks as percentiles from 0 to
   1 (higher = more attractive). The composite score is the simple average of
   the four percentile ranks.
5. Go long the top 20% of stocks by composite score at equal weight, totalling
   +0.5 of NAV. Go short the bottom 20% at equal weight, totalling -0.5 of NAV.
   Gross exposure is 1.0 and the portfolio is dollar-neutral.
6. Rebalance fully each month-end; trades execute at the next session's close.

Implementation notes
* The window is the last 253 rows (t-252 .. t). Stocks with any NaN or a
  non-positive price in that window are dropped.
* Momentum = close[t-21] / close[t-252] - 1; reversal = -(close[t] /
  close[t-21] - 1); volatility = sample std (ddof=1) of the 252 daily returns
  in the window; 52-week high = close[t] / max of the last 252 closes.
* Percentile ranks use pandas rank(pct=True) (average method for ties), so
  they lie in (0, 1].
* Each leg holds floor(20% of valid stocks) names. Ties in the composite score
  are broken by ticker (alphabetical) for determinism.
* Per the extraction step's note: if fewer than 50 stocks have a full window,
  return None (no change). This is a data-availability guard, not a filter.
* The engine's forced first decision (not a month-end) uses the same rules.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 253          # rows: t-252 .. t
SKIP = 21             # sessions skipped for momentum / reversal horizon
HIGH_WINDOW = 252     # closes in the 52-week-high window
QUANTILE = 0.20
LEG_GROSS = 0.5
MIN_STOCKS = 50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < WINDOW:
            return None
        window = prices.iloc[-WINDOW:]
        valid = window.columns[window.notna().all() & (window > 0).all()]
        if len(valid) < MIN_STOCKS:
            return None
        p = window[valid]

        close = p.iloc[-1]
        close_skip = p.iloc[-1 - SKIP]
        close_start = p.iloc[0]

        momentum = close_skip / close_start - 1.0
        reversal = -(close / close_skip - 1.0)
        low_vol = -p.pct_change().iloc[1:].std()
        high_prox = close / p.iloc[-HIGH_WINDOW:].max()

        signals = pd.DataFrame(
            {"mom": momentum, "rev": reversal, "vol": low_vol, "high": high_prox}
        ).dropna()
        if len(signals) < MIN_STOCKS:
            return None
        score = signals.rank(pct=True).mean(axis=1)

        n = int(len(score) * QUANTILE)
        if n < 1:
            return None
        table = pd.DataFrame({"score": score, "ticker": score.index.astype(str)})
        longs = table.sort_values(["score", "ticker"], ascending=[False, True]).index[:n]
        shorts = table.sort_values(["score", "ticker"], ascending=[True, True]).index[:n]

        result: dict[str, float] = {}
        for t in longs:
            result[str(t)] = LEG_GROSS / n
        for t in shorts:
            result[str(t)] = -LEG_GROSS / n
        return result

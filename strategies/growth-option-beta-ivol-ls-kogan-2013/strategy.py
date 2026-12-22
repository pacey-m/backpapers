"""Growth-option proxy long-short (beta and idiosyncratic volatility composite).

Paper: Kogan, L. and Papanikolaou, D. (2013), "Firm Characteristics and Stock
Returns: The Role of Investment-Specific Shocks", Review of Financial Studies
26(11), 2718-2759. doi:10.1093/rfs/hht026

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. SPY serves only as the
   market series and its weight is always 0.
2. At each month-end, use the last 252 sessions of daily simple returns.
   Require at least 200 valid observations for a stock.
3. For each stock, regress its daily returns on SPY's daily returns. Beta is
   the slope. Idiosyncratic volatility is the standard deviation of the
   residuals.
4. Rank stocks cross-sectionally on beta and on idiosyncratic volatility
   (percentile ranks, 0 to 1). The growth-option score is the average of the
   two ranks.
5. Go long the bottom 20% of stocks by score (lowest) in equal weight, with
   total long weight +0.5.
6. Go short the top 20% of stocks by score (highest) in equal weight, with
   total short weight -0.5.
7. Gross exposure is 1.0 and the portfolio is dollar-neutral. Rebalance
   monthly, replacing the full target weights each month-end.

Implementation notes
* lookback = 253 rows gives 252 daily simple returns (p_t / p_{t-1} - 1).
* A valid observation is a session where both the stock's and SPY's returns
  are finite. Each stock's OLS (with intercept) uses only its valid sessions;
  stocks with fewer than 200 are skipped.
* Idiosyncratic volatility is the residual standard deviation with ddof=1
  (OLS residuals with an intercept have mean zero, so sqrt(SSR / (n - 1))).
* Percentile ranks use pandas rank(pct=True) (average ranks for ties).
* Each tail holds floor(20% x N) stocks (at least 1). Ties in the score are
  broken by ticker. If fewer than 50 stocks have a valid score, hold nothing.
* The engine's forced first decision is not a month-end; the same rule is
  applied to the latest 252 sessions there.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
WINDOW = 252
MIN_OBS = 200
TAIL = 0.20
LONG_TOTAL = 0.5
SHORT_TOTAL = -0.5
MIN_STOCKS = 50


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if MARKET not in prices.columns:
            return {}
        rets = (prices / prices.shift(1) - 1.0).iloc[-WINDOW:]
        rets = rets.replace([np.inf, -np.inf], np.nan)
        x = rets[MARKET]
        stocks = rets.drop(columns=[MARKET])

        valid = stocks.notna() & x.notna().to_numpy()[:, None]
        n = valid.sum()
        X = stocks.where(valid, np.nan).notna().mul(x.fillna(0.0), axis=0).where(valid)
        Y = stocks.where(valid)

        mx = X.sum() / n
        my = Y.sum() / n
        dx = X - mx
        dy = Y - my
        sxx = (dx * dx).sum()
        sxy = (dx * dy).sum()
        beta = sxy / sxx
        alpha = my - beta * mx
        resid = Y - alpha - X * beta
        ssr = (resid * resid).sum()
        ivol = np.sqrt(ssr / (n - 1))

        ok = (n >= MIN_OBS) & (sxx > 0) & np.isfinite(beta) & np.isfinite(ivol)
        beta = beta[ok]
        ivol = ivol[ok]
        if len(beta) < MIN_STOCKS:
            return {}

        score = (beta.rank(pct=True) + ivol.rank(pct=True)) / 2.0
        ordered = score.sort_index().sort_values(kind="stable")
        k = max(1, int(math.floor(TAIL * len(ordered))))
        longs = list(ordered.index[:k])
        shorts = list(ordered.index[-k:])

        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = float(LONG_TOTAL / k)
        for t in shorts:
            out[str(t)] = float(SHORT_TOTAL / k)
        return out

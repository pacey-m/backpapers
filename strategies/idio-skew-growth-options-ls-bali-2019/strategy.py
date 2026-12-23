"""Idiosyncratic skewness (growth-options proxy) long-short on the S&P 500.

Paper: Bali, T. G., Del Viva, L., Lambertides, N. and Trigeorgis, L. (2019),
"Growth Options and Related Stock Market Anomalies: Profitability, Distress,
Lotteryness, and Volatility", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109019000619

Rules (meta.json "rules"):
1. Decide on the last session of each month, using the closes of the current
   S&P 500 members and SPY.
2. For each stock with at least 240 valid daily returns in the last 252
   sessions, compute daily simple returns for the stock and for SPY.
3. Regress the stock's daily returns on SPY's daily returns over those 252
   sessions (OLS with intercept) and keep the residuals.
4. Idiosyncratic skewness is the sample skewness (third standardised moment)
   of those residuals.
5. Rank stocks by this skewness. Go long the 20% of stocks with the lowest
   skewness, equal weighted, for a total long weight of +1.0.
6. Short the 20% of stocks with the highest skewness, equal weighted, for a
   total short weight of -1.0.
7. SPY has weight 0 and all other stocks have weight 0. The portfolio is
   dollar neutral with gross exposure 2.
8. Hold until the next month-end rebalance.

Implementation notes
* The window is the last 253 closes (252 daily returns). A return is valid when
  both closes are priced; the regression uses the sessions where both the stock
  and SPY returns are valid, and a stock needs at least 240 of them.
* Skewness uses the biased (population) estimator m3 / m2^1.5 of the residuals.
  Stocks whose residual variance is zero are skipped.
* Each leg holds floor(20% of qualifying stocks) names (at least 1). Ties in
  skewness are broken by ticker so the ranking is deterministic.
* If fewer than 50 stocks qualify, the portfolio is flat (all weights 0).
* The engine's forced first decision is not a month-end; the same rule is
  applied there on the latest closes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
WINDOW = 252
MIN_VALID = 240
QUANTILE = 0.20
MIN_STOCKS = 50
LEG_WEIGHT = 1.0


def _idio_skew(y: np.ndarray, x: np.ndarray) -> float | None:
    """Population skewness of OLS residuals of y on x (with intercept)."""
    mask = np.isfinite(y) & np.isfinite(x)
    if int(mask.sum()) < MIN_VALID:
        return None
    yv, xv = y[mask], x[mask]
    xd = xv - xv.mean()
    var_x = float((xd ** 2).sum())
    if var_x <= 0.0:
        return None
    beta = float((xd * (yv - yv.mean())).sum()) / var_x
    alpha = float(yv.mean()) - beta * float(xv.mean())
    resid = yv - alpha - beta * xv
    resid = resid - resid.mean()
    m2 = float((resid ** 2).mean())
    if m2 <= 1e-20:
        return None
    m3 = float((resid ** 3).mean())
    value = m3 / m2 ** 1.5
    return value if np.isfinite(value) else None


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if MARKET not in prices.columns:
            return {}
        window = prices.iloc[-(WINDOW + 1):]
        rets = (window / window.shift(1) - 1.0).iloc[1:]
        rets = rets.replace([np.inf, -np.inf], np.nan)
        mkt = rets[MARKET].to_numpy(dtype=float)

        skews: list[tuple[float, str]] = []
        for ticker in rets.columns:
            if ticker == MARKET:
                continue
            value = _idio_skew(rets[ticker].to_numpy(dtype=float), mkt)
            if value is not None:
                skews.append((value, str(ticker)))

        if len(skews) < MIN_STOCKS:
            return {MARKET: 0.0}

        skews.sort()
        n_leg = max(1, int(len(skews) * QUANTILE))
        longs = [t for _, t in skews[:n_leg]]
        shorts = [t for _, t in skews[-n_leg:]]

        result: dict[str, float] = {MARKET: 0.0}
        for t in longs:
            result[t] = LEG_WEIGHT / n_leg
        for t in shorts:
            result[t] = -LEG_WEIGHT / n_leg
        return result

"""Beta-hedged betting-against-beta on S&P 500 members.

Paper: Drobetz, W., Hollstein, F., Otto, T. and Prokopczuk, M. (2024),
"Estimating Stock Market Betas via Machine Learning", Journal of Financial and
Quantitative Analysis 60(3), 1074-1110. doi:10.1017/s0022109024000036

Rules (meta.json "rules"):
1. Decision date: last NYSE session of each month. Universe: S&P 500 members on
   that date that have at least 252 sessions of valid closes.
2. Compute daily simple returns for each stock and for SPY (the market proxy).
3. For each stock compute two OLS betas against SPY: a 1-year beta from the last
   252 daily returns and a 3-month beta from the last 63 daily returns.
4. Predicted beta = 0.67 * (0.5 * beta_1y + 0.5 * beta_3m) + 0.33 * 1.0
   (Vasicek-style shrinkage toward 1; stands in for the paper's ML forecast).
5. Rank stocks by predicted beta. Long portfolio = lowest decile (about 50
   stocks), short portfolio = highest decile.
6. Within each leg, weight stocks equally. Scale so the long leg sums to +0.5 of
   NAV and the short leg sums to -0.5 of NAV.
7. Compute the long-short portfolio beta as the sum of weight times predicted
   beta. Set the SPY weight to the negative of that value, capped at 0.5 in
   absolute value (gross exposure at most 1.5).
8. Hold until the next month-end, then recompute everything. Cash earns nothing.

Implementation notes
* The rules list contains a duplicated, unsimplified beta formula; the
  simplified one (rule 4 above) is used, as instructed by the extraction step.
* A stock is eligible only if all of its last 253 closes are present, so it has
  252 valid daily returns ending at the decision date (inclusive). Stocks with
  any missing or non-finite return in that window are dropped.
* OLS beta = sample covariance(stock, SPY) / sample variance(SPY) over the
  window (an OLS slope with intercept).
* Decile size = floor(number of eligible stocks / 10). Ties in predicted beta
  are broken by ticker so the result is deterministic.
* The engine's forced first decision is not a month-end; the same computation
  runs on it using the latest close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
WINDOW_1Y = 252
WINDOW_3M = 63
SHRINK = 0.67
PRIOR = 1.0
LEG_GROSS = 0.5
HEDGE_CAP = 0.5


def _ols_beta(stock_rets: pd.DataFrame, mkt_rets: pd.Series) -> pd.Series:
    """Column-wise OLS slope of each stock's returns on the market's returns."""
    mc = mkt_rets - mkt_rets.mean()
    rc = stock_rets - stock_rets.mean()
    var_m = float((mc ** 2).sum())
    if var_m <= 0.0:
        return pd.Series(np.nan, index=stock_rets.columns)
    return rc.mul(mc, axis=0).sum() / var_m


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if MARKET not in prices.columns or len(prices) < WINDOW_1Y + 1:
            return {}
        closes = prices.iloc[-(WINDOW_1Y + 1):]
        rets = (closes / closes.shift(1) - 1.0).iloc[1:]

        mkt = rets[MARKET]
        if not np.isfinite(mkt.to_numpy()).all():
            return {}
        stocks = rets.drop(columns=[MARKET])
        ok = np.isfinite(stocks.to_numpy()).all(axis=0)
        stocks = stocks.loc[:, ok]
        if stocks.shape[1] < 10:
            return {}

        beta_1y = _ols_beta(stocks, mkt)
        beta_3m = _ols_beta(stocks.iloc[-WINDOW_3M:], mkt.iloc[-WINDOW_3M:])
        pred = SHRINK * (0.5 * beta_1y + 0.5 * beta_3m) + (1.0 - SHRINK) * PRIOR
        pred = pred[np.isfinite(pred.to_numpy())]

        n = len(pred)
        k = n // 10
        if k < 1:
            return {}
        ranked = pred.sort_index().sort_values(kind="stable")
        longs = ranked.index[:k]
        shorts = ranked.index[-k:]

        w_long = LEG_GROSS / k
        w_short = -LEG_GROSS / k
        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = float(w_long)
        for t in shorts:
            out[str(t)] = float(w_short)

        net_beta = float(w_long * pred[longs].sum() + w_short * pred[shorts].sum())
        spy_w = min(max(-net_beta, -HEDGE_CAP), HEDGE_CAP)
        if np.isfinite(spy_w) and spy_w != 0.0:
            out[MARKET] = float(spy_w)
        return out

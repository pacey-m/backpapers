"""Betting Against Beta (S&P 500 proxy of an Asian-markets study).

Paper: Rakhyani, S. and Sehgal, S. (2026), "How Do Beta and Other Risk-Based
Portfolio Strategies Perform in Major Asian Markets?", International Journal of
Finance & Economics. doi:10.1002/ijfe.70329

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each month-end decision date. A stock is
   eligible only if it has at least 200 valid daily returns in the last 252
   sessions.
2. At each month-end, compute daily simple returns over the last 252 sessions
   for each eligible stock and for SPY.
3. Estimate each stock's beta as cov(stock, SPY) / var(SPY), using the
   overlapping days on which both have returns.
4. Shrink each beta toward 1: beta_s = 0.6 * beta + 0.4.
5. Rank the eligible stocks by beta_s and compute z = rank minus the
   cross-sectional mean rank.
6. Long-leg weights: for stocks with z < 0, w_L = |z| / sum(|z| over z < 0).
   Short-leg weights: for stocks with z > 0, w_H = z / sum(z over z > 0).
   Each leg's weights sum to 1.
7. Compute each leg's beta as the weighted average of beta_s within that leg:
   beta_L for the long leg and beta_H for the short leg.
8. Target weights: +w_L / beta_L for each long-leg stock and -w_H / beta_H for
   each short-leg stock. This makes the portfolio approximately beta-neutral.
9. If the gross exposure (sum of absolute weights) exceeds 2, scale all weights
   down proportionally so that it equals 2.
10. SPY's weight is always 0. Unused capital stays in cash and earns nothing.
    Hold the positions until the next month-end rebalance.

Implementation notes
* lookback = 253 rows gives 252 daily returns. Returns are computed as
  price / previous price - 1 without filling gaps, so a missing price gives a
  missing return.
* "Valid daily returns" counts the stock's non-missing returns in the window.
  Covariance and variance use only the days where both the stock and SPY have a
  return (sample estimates, n - 1); a stock whose SPY variance over its
  overlapping days is not positive is skipped.
* Rank ties use the average rank (from the extraction notes).
* Safeguards from the extraction notes: with fewer than 20 eligible stocks the
  portfolio is flat; a leg beta at or below 0.1 is floored at 0.1.
* Stocks no longer in the index are not in ``prices`` and get weight 0 (the
  engine sells them). The forced first decision is not a month-end; the latest
  252 sessions are used there as well.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
WINDOW = 252
MIN_VALID = 200
SHRINK = 0.6
MIN_STOCKS = 20
LEG_BETA_FLOOR = 0.1
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(WINDOW + 1):]
        rets = (window / window.shift(1) - 1.0).iloc[1:]
        market = rets[MARKET]
        stocks = rets.drop(columns=[MARKET])

        valid = stocks.notna().sum()
        stocks = stocks.loc[:, valid >= MIN_VALID]
        if stocks.shape[1] < MIN_STOCKS:
            return {MARKET: 0.0}

        both = stocks.notna() & market.notna().to_numpy()[:, None]
        r = stocks.where(both)
        m = pd.DataFrame({c: market for c in stocks.columns}, index=stocks.index).where(both)
        n = both.sum()
        r_dev = r - r.mean()
        m_dev = m - m.mean()
        cov = (r_dev * m_dev).sum() / (n - 1)
        var = (m_dev ** 2).sum() / (n - 1)

        ok = (n >= 2) & (var > 0.0)
        beta = (cov[ok] / var[ok]).dropna()
        if len(beta) < MIN_STOCKS:
            return {MARKET: 0.0}
        beta_s = SHRINK * beta + (1.0 - SHRINK)

        rank = beta_s.rank(method="average")
        z = rank - rank.mean()
        low = z[z < 0].abs()
        high = z[z > 0]
        if low.sum() <= 0.0 or high.sum() <= 0.0:
            return {MARKET: 0.0}
        w_l = low / low.sum()
        w_h = high / high.sum()

        beta_l = max(float((w_l * beta_s[w_l.index]).sum()), LEG_BETA_FLOOR)
        beta_h = max(float((w_h * beta_s[w_h.index]).sum()), LEG_BETA_FLOOR)

        target = pd.concat([w_l / beta_l, -w_h / beta_h])
        gross = float(target.abs().sum())
        if gross > MAX_GROSS:
            target = target * (MAX_GROSS / gross)

        out = {str(t): float(w) for t, w in target.sort_index().items()}
        out[MARKET] = 0.0
        return out

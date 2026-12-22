"""Idiosyncratic volatility conditioned on mispricing (arbitrage asymmetry).

Paper: Stambaugh, R. F., Yu, J. and Yuan, Y. (2015), "Arbitrage Asymmetry and
the Idiosyncratic Volatility Puzzle", Journal of Finance 70(5), 1903-1948.
doi:10.1111/jofi.12286

Rules (meta.json "rules"):
1. At each month-end, take the current S&P 500 members that have at least 260
   sessions of adjusted closes.
2. Compute daily returns. Build an equal-weight market return as the
   cross-sectional mean of the members' daily returns.
3. IVOL = standard deviation of the residuals from regressing each stock's
   daily returns on the market return over the last 63 sessions (OLS with
   intercept).
4. Mispricing score = average of three cross-sectional percentile ranks.
   (a) 12-1 momentum, the return from t-252 to t-21, where a high value means
   underpriced. (b) 1-month reversal, the return over the last 21 sessions,
   where a low value means underpriced. (c) MAX, the largest daily return over
   the last 21 sessions, where a low value means underpriced.
5. Underpriced group = the 30% of stocks with the best (most underpriced)
   scores. Overpriced group = the 30% with the worst scores.
6. Within the underpriced group, go long the half with higher IVOL,
   equal-weighted, with a total of +0.5 of NAV. Within the overpriced group,
   go short the half with higher IVOL, equal-weighted, with a total of -0.5.
7. All other stocks get zero weight. Gross exposure is 1.0 and net exposure is
   about 0. Rebalance monthly and hold to the next month-end.

Implementation notes
* Eligible stocks: columns with no NaN (and positive prices) across the full
  260-session window (lookback = 260). If fewer than 50 remain, hold nothing.
* The market return is the mean daily return of the eligible stocks only.
* Rows: t is the last row; t-21 is iloc[-22] and t-252 is iloc[-253].
  Momentum = P(t-21) / P(t-252) - 1; reversal = P(t) / P(t-21) - 1; MAX = the
  largest of the last 21 daily returns (both windows end on t).
* IVOL uses the last 63 daily returns; residual standard deviation with
  ddof = 1 (a constant factor, so it does not affect the ranking).
* Percentile ranks use pandas rank(pct=True) (average ranks for ties). Higher
  score = more underpriced: score = mean(rank(mom), rank(-rev), rank(-max)).
* Group size = floor(30% of eligible stocks); "half" = floor(group / 2), at
  least 1. Ties in score or IVOL are broken by ticker (alphabetical).
* The engine's forced first decision is not a month-end; the same rules are
  applied to the latest close there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LOOKBACK = 260
MOM_LONG = 252
MOM_SKIP = 21
SHORT_WINDOW = 21
IVOL_WINDOW = 63
GROUP_FRAC = 0.30
SIDE_GROSS = 0.5
MIN_STOCKS = 50


def _order(values: pd.Series, ascending: bool) -> list[str]:
    """Tickers sorted by value, ties broken alphabetically by ticker."""
    df = pd.DataFrame({"ticker": values.index.astype(str), "value": values.to_numpy()})
    df = df.sort_values(["value", "ticker"], ascending=[ascending, True], kind="mergesort")
    return df["ticker"].tolist()


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = LOOKBACK

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LOOKBACK:
            return {}
        window = prices.iloc[-LOOKBACK:]
        valid = window.notna().all() & (window > 0).all()
        px = window.loc[:, valid]
        if px.shape[1] < MIN_STOCKS:
            return {}

        rets = px.pct_change().iloc[1:]
        market = rets.mean(axis=1)

        # IVOL: residual std from OLS of stock returns on the market (with intercept).
        r = rets.iloc[-IVOL_WINDOW:]
        m = market.iloc[-IVOL_WINDOW:]
        m_dev = m - m.mean()
        r_dev = r - r.mean()
        var_m = float((m_dev ** 2).sum())
        if var_m <= 0.0:
            return {}
        beta = r_dev.mul(m_dev, axis=0).sum() / var_m
        resid = r_dev - np.outer(m_dev.to_numpy(), beta.to_numpy())
        ivol = resid.std(ddof=1)

        # Mispricing proxies.
        mom = px.iloc[-1 - MOM_SKIP] / px.iloc[-1 - MOM_LONG] - 1.0
        rev = px.iloc[-1] / px.iloc[-1 - SHORT_WINDOW] - 1.0
        mx = rets.iloc[-SHORT_WINDOW:].max()

        score = (
            mom.rank(pct=True) + (-rev).rank(pct=True) + (-mx).rank(pct=True)
        ) / 3.0

        ok = score.notna() & ivol.notna() & np.isfinite(ivol)
        score = score[ok]
        ivol = ivol[ok]
        n = len(score)
        if n < MIN_STOCKS:
            return {}

        group = int(GROUP_FRAC * n)
        half = max(group // 2, 1)
        if group < 1:
            return {}

        ranked = _order(score, ascending=False)
        under = ranked[:group]
        over = ranked[-group:]

        longs = _order(ivol[under], ascending=False)[:half]
        shorts = _order(ivol[over], ascending=False)[:half]

        out: dict[str, float] = {}
        for t in longs:
            out[t] = SIDE_GROSS / len(longs)
        for t in shorts:
            out[t] = -SIDE_GROSS / len(shorts)
        return out

"""Anomaly leg momentum on S&P 500 stocks.

Paper: Avramov, D., Cheng, S., Schreiber, A. and Shemer, J. (2017), "Scaling up
Market Anomalies", The Journal of Investing 26(3), 89-105.
doi:10.3905/joi.2017.26.3.089

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time). Rebalance on
   the last session of each month.
2. Define six price-based anomaly scores for each stock at a formation date.
   (1) Momentum: return from t-252 to t-21 sessions, high is long.
   (2) 52-week-high proximity: close divided by the maximum close over 252
   sessions, high is long. (3) Low volatility: std of daily returns over 60
   sessions, low is long. (4) Low beta: beta of daily returns over 252 sessions
   against the equal-weight average return of all stocks in the window, low is
   long. (5) MAX: the maximum daily return over the last 21 sessions, low is
   long. (6) Short-term reversal: return over the last 21 sessions, low is long.
3. For each anomaly, the long leg is the top quintile by favourable score and
   the short leg is the bottom quintile. Both legs are equal-weighted. This
   gives 6 long legs and 6 short legs.
4. Leg momentum: form each leg's stock lists using data as of 21 sessions before
   the decision date (the previous formation date). Compute each leg's
   equal-weight return over the following 21 sessions up to the decision date.
   Stocks lacking data over that window are dropped.
5. Select the 2 long legs with the highest past one-month return. Select the 2
   short legs with the lowest past one-month return, meaning the short legs
   that fell most.
6. Now recompute the anomaly scores and legs as of the decision date. Take the
   stocks in the selected long legs and the selected short legs.
7. Weights: long stocks get a total of +0.5, split equally across the selected
   long legs and then equally across stocks within each leg (summing weights if
   a stock appears twice). Short stocks get a total of -0.5, split the same way.
   Gross exposure is 1.0, net is about 0.
8. Hold until the next month-end, then recompute. Stocks with insufficient
   history (fewer than 253 sessions) are excluded from scoring.

Implementation notes
* A stock is scorable at a formation date if it has 253 consecutive positive,
  non-NaN closes ending at that date (252 daily returns). The previous formation
  date's scores use the price window truncated by its last 21 rows.
* The stocks available at the previous formation date are the columns passed on
  the decision date (today's index members); that is all the engine provides.
* The beta benchmark is the equal-weight mean daily return of the stocks
  scorable at that formation date.
* "Low is long" scores are negated so that a higher favourable score is always
  better. Quintile size is floor(n / 5) stocks. Ties are broken by ticker.
* Leg return = mean simple return from 21 sessions before the decision date to
  the decision date over the leg's stocks with both prices available.
* If fewer than 20 stocks are scorable at either formation date, or the window
  is too short, the portfolio is flat (all zero).
* A stock in both a selected long leg and a selected short leg gets the net of
  the two weights (summing, as rule 7 says).
* The forced first decision is not a month-end; the rules are applied as of
  that date all the same.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HIST = 253            # closes needed to score a stock (252 returns)
STEP = 21             # one month in sessions
VOL_WINDOW = 60
N_SELECT = 2
LEG_TOTAL = 0.5
MIN_STOCKS = 20
ANOMALIES = ["mom", "high52", "lowvol", "lowbeta", "lowmax", "reversal"]


def _scores(window: pd.DataFrame) -> pd.DataFrame | None:
    """Favourable anomaly scores (higher = long) at the window's last row."""
    if len(window) < HIST:
        return None
    last = window.iloc[-HIST:]
    ok = last.notna().all() & (last > 0).all()
    px = last.loc[:, ok]
    px = px.reindex(columns=sorted(px.columns))
    if px.shape[1] < MIN_STOCKS:
        return None
    rets = px.pct_change().iloc[1:]
    mkt = rets.mean(axis=1)
    dm = mkt - mkt.mean()
    var_m = float((dm ** 2).sum())
    cov = (rets - rets.mean()).mul(dm, axis=0).sum()
    beta = cov / var_m if var_m > 0 else pd.Series(np.nan, index=px.columns)
    close = px.iloc[-1]
    scores = pd.DataFrame({
        "mom": px.iloc[-1 - STEP] / px.iloc[0] - 1.0,
        "high52": close / px.iloc[-252:].max(),
        "lowvol": -rets.iloc[-VOL_WINDOW:].std(),
        "lowbeta": -beta,
        "lowmax": -rets.iloc[-STEP:].max(),
        "reversal": -(close / px.iloc[-1 - STEP] - 1.0),
    })
    return scores.replace([np.inf, -np.inf], np.nan)


def _legs(scores: pd.DataFrame) -> dict[str, tuple[list[str], list[str]]]:
    """{anomaly: (long leg tickers, short leg tickers)} by quintile."""
    legs = {}
    for name in ANOMALIES:
        s = scores[name].dropna().sort_index().sort_values(kind="mergesort")
        k = len(s) // 5
        if k < 1:
            continue
        legs[name] = (list(s.index[-k:]), list(s.index[:k]))
    return legs


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < HIST + STEP:
            return {}
        prev_scores = _scores(prices.iloc[:-STEP])
        now_scores = _scores(prices)
        if prev_scores is None or now_scores is None:
            return {}

        # Past one-month return of each leg formed at the previous formation date.
        stock_ret = prices.iloc[-1] / prices.iloc[-1 - STEP] - 1.0
        stock_ret = stock_ret.replace([np.inf, -np.inf], np.nan)
        long_ret: list[tuple[float, int, str]] = []
        short_ret: list[tuple[float, int, str]] = []
        for i, (name, (lg, sh)) in enumerate(_legs(prev_scores).items()):
            rl = stock_ret.reindex(lg).dropna()
            rs = stock_ret.reindex(sh).dropna()
            if len(rl) > 0:
                long_ret.append((float(rl.mean()), i, name))
            if len(rs) > 0:
                short_ret.append((float(rs.mean()), i, name))

        best_long = [n for _, _, n in sorted(long_ret, key=lambda x: (-x[0], x[1]))[:N_SELECT]]
        worst_short = [n for _, _, n in sorted(short_ret, key=lambda x: (x[0], x[1]))[:N_SELECT]]

        # Current legs, weighted equally across legs, then across stocks.
        now_legs = _legs(now_scores)
        out: dict[str, float] = {}
        long_sel = [n for n in best_long if n in now_legs and now_legs[n][0]]
        short_sel = [n for n in worst_short if n in now_legs and now_legs[n][1]]
        for n in long_sel:
            stocks = now_legs[n][0]
            w = LEG_TOTAL / len(long_sel) / len(stocks)
            for t in stocks:
                out[t] = out.get(t, 0.0) + w
        for n in short_sel:
            stocks = now_legs[n][1]
            w = LEG_TOTAL / len(short_sel) / len(stocks)
            for t in stocks:
                out[t] = out.get(t, 0.0) - w
        return {str(t): float(w) for t, w in out.items() if w != 0.0 and np.isfinite(w)}

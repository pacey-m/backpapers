"""Combined price anomalies, long-short (Fama-MacBeth).

Paper: Chen, A. Y. and Velikov, M. (2023), "Zeroing In on the Expected Returns
of Anomalies", Journal of Financial and Quantitative Analysis 58(3), 968-1004.
doi:10.1017/s0022109022000874

Rules (meta.json "rules"):
1. Rebalance at the last session of each month t. Use only the most recent 500
   sessions of adjusted closes, ending at t, for the stocks that are S&P 500
   members at t. P[s-k] below means a stock's close k sessions before session s,
   and daily returns are close-to-close simple returns.
2. A stock is eligible at a month-end session s if it has all 253 closes from
   s-252 to s, with no gaps.
3. For each eligible stock at s compute eight characteristics: (1) 12-month
   momentum P[s-21]/P[s-252]-1; (2) 6-month momentum P[s-21]/P[s-126]-1;
   (3) last-month return P[s]/P[s-21]-1; (4) 52-week-high ratio P[s] divided by
   the highest close from s-251 to s; (5) volatility, the standard deviation of
   the last 21 daily returns; (6) the largest of the last 21 daily returns;
   (7) beta, the covariance of the stock's last 252 daily returns with the
   equal-weighted average daily return of all stocks eligible at s, divided by
   the variance of that average; (8) same-month seasonality P[s-231]/P[s-252]-1.
4. At each month-end s, rank each characteristic across the eligible stocks,
   divide the rank (1 = lowest, ties averaged) by the number of eligible stocks
   and subtract 0.5.
5. For every past month-end s in the 500-session window that has eligible stocks
   and whose following month-end is no later than t, run an ordinary least
   squares regression across stocks of the return from s to the next month-end
   on an intercept and the eight ranked characteristics at s. Use stocks
   eligible at s that have a close at the next month-end.
6. Average each of the eight slope coefficients, with equal weight, over all
   these monthly regressions. If fewer than 9 regressions are available, hold
   nothing.
7. The forecast for each stock eligible at t is the sum of the eight average
   slopes times its ranked characteristics at t.
8. Long leg with a 20/40 buy/hold band: a stock enters if its forecast is in the
   top 20% of eligible stocks; a stock already held long stays as long as it is
   eligible and in the top 40%; otherwise it is sold.
9. Short leg, mirrored: a stock enters if its forecast is in the bottom 20%; a
   stock already held short stays as long as it is eligible and in the bottom
   40%; otherwise it is covered.
10. At each rebalance give the long names equal weights summing to +100% of NAV
    and the short names equal weights summing to -100% of NAV (gross exposure
    200%, net zero).

Implementation notes
* A month-end is the last row of a calendar month in the window. The decision
  date counts as a month-end only if ctx.is_month_end. On the engine's forced
  first decision (not a month-end) the forecast is made at the decision date,
  and regressions use completed month-ends only.
* A past month-end needs at least 253 rows up to and including it in the window.
* A cross-section with fewer than 50 eligible stocks is skipped; if this happens
  at the decision date, nothing is held.
* Percentile = forecast rank / N (ascending, ties averaged). Top 20% is > 0.8,
  top 40% is > 0.6, bottom 20% is <= 0.2, bottom 40% is <= 0.4.
* A position is long or short according to the sign of its current weight. Names
  left out of the returned weights (including ineligible ones) are closed.
* Each leg is scaled by 1 - 1e-12 so that rounding cannot push gross exposure
  above 200%.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HISTORY = 252          # rows needed before s (253 closes including s)
SKIP = 21
SIX_MONTHS = 126
SEASON_END = 231
MIN_STOCKS = 50
MIN_REGRESSIONS = 9
ENTER_LONG = 0.8
STAY_LONG = 0.6
ENTER_SHORT = 0.2
STAY_SHORT = 0.4
LEG_GROSS = 1.0 - 1e-12


def _cross_section(values: np.ndarray, s: int) -> tuple[np.ndarray, np.ndarray] | None:
    """Eligible column indices at row s and their ranked characteristics."""
    window = values[s - HISTORY : s + 1]
    eligible = np.flatnonzero(np.isfinite(window).all(axis=0))
    count = len(eligible)
    if count < MIN_STOCKS:
        return None
    p = window[:, eligible]
    now_row = HISTORY
    daily = p[1:] / p[:-1] - 1.0
    recent = daily[-SKIP:]

    market = daily.mean(axis=1)
    market_dev = market - market.mean()
    beta = market_dev @ (daily - daily.mean(axis=0)) / (market_dev @ market_dev)

    characteristics = np.column_stack(
        [
            p[now_row - SKIP] / p[now_row - HISTORY] - 1.0,
            p[now_row - SKIP] / p[now_row - SIX_MONTHS] - 1.0,
            p[now_row] / p[now_row - SKIP] - 1.0,
            p[now_row] / p[1:].max(axis=0),
            recent.std(axis=0, ddof=1),
            recent.max(axis=0),
            beta,
            p[now_row - SEASON_END] / p[now_row - HISTORY] - 1.0,
        ]
    )
    ranks = pd.DataFrame(characteristics).rank(method="average").to_numpy()
    return eligible, ranks / count - 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        values = prices.to_numpy(dtype=float)
        rows = len(values)
        if rows <= HISTORY:
            return {}

        current = _cross_section(values, rows - 1)
        if current is None:
            return {}

        months = prices.index.to_period("M")
        month_ends = [k for k in range(rows - 1) if months[k] != months[k + 1]]
        if ctx.is_month_end:
            month_ends.append(rows - 1)

        slopes = []
        for s, following in zip(month_ends[:-1], month_ends[1:]):
            if s < HISTORY:
                continue
            section = _cross_section(values, s)
            if section is None:
                continue
            eligible, ranked = section
            forward = values[following, eligible] / values[s, eligible] - 1.0
            usable = np.isfinite(forward)
            design = np.column_stack([np.ones(int(usable.sum())), ranked[usable]])
            coefficients = np.linalg.lstsq(design, forward[usable], rcond=None)[0]
            slopes.append(coefficients[1:])

        if len(slopes) < MIN_REGRESSIONS:
            return {}

        eligible, ranked = current
        forecast = pd.Series(ranked @ np.mean(slopes, axis=0), index=prices.columns[eligible])
        percentile = forecast.rank(method="average") / len(forecast)

        longs = []
        shorts = []
        for ticker, pct in percentile.items():
            held = ctx.holdings.get(ticker, 0.0)
            if pct > ENTER_LONG or (held > 0.0 and pct > STAY_LONG):
                longs.append(ticker)
            elif pct <= ENTER_SHORT or (held < 0.0 and pct <= STAY_SHORT):
                shorts.append(ticker)

        target: dict[str, float] = {}
        for ticker in longs:
            target[ticker] = LEG_GROSS / len(longs)
        for ticker in shorts:
            target[ticker] = -LEG_GROSS / len(shorts)
        return target

"""Multi-factor expected return model (price-based factors).

Paper: Haugen, R. A. and Baker, N. L. (1996), "Commonality in the determinants
of expected stock returns", Journal of Financial Economics.
doi:10.1016/0304-405x(95)00868-f

Rules (meta.json "rules"):
1. Universe: on each decision date (last session of the month), the S&P 500
   members on that date. Month-end prices are the adjusted close on the last
   session of each calendar month; the decision date is the latest month-end.
2. For each stock and each month-end s, compute eight characteristics using only
   prices up to s: (1-5) the total return over the last 1, 2, 3, 6 and 12
   months, each P(s)/P(s-k)-1 from month-end prices; (6) total volatility, the
   standard deviation of the last 126 daily returns; (7) market beta, the slope
   of an OLS regression (with intercept) of those 126 daily returns on the
   market's daily returns, where the market is the equal-weighted average daily
   return of all stocks in the price window that have a return that day; (8)
   residual volatility, the standard deviation of that regression's residuals.
3. A stock is used at month-end s only if it has all month-end prices needed and
   at least 120 of the last 126 daily returns.
4. At each month-end s, standardise each characteristic across the eligible
   stocks (subtract the mean, divide by the standard deviation), then clip the
   values to the range -3 to +3.
5. For each of the last 12 completed months, run one cross-sectional OLS
   regression with intercept: the dependent variable is each stock's return from
   month-end s to month-end s+1, and the regressors are the eight standardised
   characteristics at s. The latest regression uses the return ending on the
   decision date.
6. Average each of the eight slope coefficients over those 12 regressions. If
   fewer than 12 can be computed because of limited history, average the
   available ones, requiring at least 6; with fewer than 6, hold nothing. A
   regression is skipped if it has fewer than 100 eligible stocks.
7. At the decision date, the forecast for each eligible stock is the sum of its
   eight standardised characteristics times the average slopes (the intercept is
   ignored).
8. Rank eligible stocks by forecast. Buy the top tenth (number of eligible
   stocks divided by 10, rounded down) with equal weights summing to +100% of
   NAV, and short the bottom tenth with equal weights summing to -100% of NAV.
   All other stocks have zero weight.
9. Hold until the next month-end and then rebalance.

Implementation notes
* Month-end prices are the rows that are last in their calendar month, with no
  forward filling. The decision date is the last row. (At the engine's forced
  initial decision, which may not be a month-end, the latest close stands in.)
* Daily returns are missing if either of the two closes is missing.
* All standard deviations use ddof=1. A characteristic with zero standard
  deviation is set to 0.
* Standardisation uses all stocks eligible at s. A regression then uses those
  that also have a price at s+1, and needs at least 100 of them.
* History limit: 12 full regressions need 25 month-ends (about 505 sessions),
  but index price history allows a lookback of only about 500. With
  lookback = 502, the oldest regression often lacks its 12-month return and is
  then skipped, so 11 are averaged (rule 6, limited history). Early decisions
  average fewer.
* Forecast ties are broken by ticker name.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RETURN_MONTHS = (1, 2, 3, 6, 12)
RISK_WINDOW = 126
MIN_DAILY_RETURNS = 120
REGRESSIONS = 12
MIN_REGRESSIONS = 6
MIN_STOCKS = 100
CLIP = 3.0
FRACTION = 10
# Guards against floating-point sums landing a hair above the gross limit of 2.0.
ROUNDING_GUARD = 1.0 - 1e-12


def _characteristics(
    values: np.ndarray,
    daily: np.ndarray,
    market: np.ndarray,
    month_rows: np.ndarray,
    i: int,
) -> tuple[np.ndarray, np.ndarray] | None:
    """Eligible column numbers and their standardised characteristics at month-end i."""
    if i < max(RETURN_MONTHS):
        return None
    row = int(month_rows[i])
    if row < RISK_WINDOW:
        return None

    window = daily[row - RISK_WINDOW + 1 : row + 1]
    month_prices = values[[month_rows[i - k] for k in (0, *RETURN_MONTHS)]]
    eligible = np.all(np.isfinite(month_prices) & (month_prices > 0.0), axis=0)
    eligible &= np.isfinite(window).sum(axis=0) >= MIN_DAILY_RETURNS
    cols = np.flatnonzero(eligible)
    if len(cols) < 2:
        return None

    total_returns = [
        month_prices[0, cols] / month_prices[j, cols] - 1.0
        for j in range(1, len(RETURN_MONTHS) + 1)
    ]

    stock = window[:, cols]
    mask = np.isfinite(stock)
    count = mask.sum(axis=0)
    mkt = market[row - RISK_WINDOW + 1 : row + 1][:, None]
    x_mean = np.where(mask, mkt, 0.0).sum(axis=0) / count
    y_mean = np.where(mask, stock, 0.0).sum(axis=0) / count
    dx = np.where(mask, mkt - x_mean, 0.0)
    dy = np.where(mask, stock - y_mean, 0.0)
    sxx = (dx ** 2).sum(axis=0)
    beta = np.divide((dx * dy).sum(axis=0), sxx, out=np.zeros(len(cols)), where=sxx > 0.0)
    residual = dy - beta * dx
    total_vol = np.sqrt((dy ** 2).sum(axis=0) / (count - 1))
    residual_vol = np.sqrt((residual ** 2).sum(axis=0) / (count - 1))

    raw = np.column_stack([*total_returns, total_vol, beta, residual_vol])
    std = raw.std(axis=0, ddof=1)
    scaled = np.where(std > 0.0, (raw - raw.mean(axis=0)) / np.where(std > 0.0, std, 1.0), 0.0)
    return cols, np.clip(scaled, -CLIP, CLIP)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 502

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        values = prices.to_numpy(dtype=float)
        daily = np.full(values.shape, np.nan)
        daily[1:] = values[1:] / values[:-1] - 1.0
        market = pd.DataFrame(daily).mean(axis=1).to_numpy()

        months = prices.index.to_period("M")
        month_rows = np.flatnonzero(~months.duplicated(keep="last"))
        last = len(month_rows) - 1

        slopes = []
        for i in range(max(last - REGRESSIONS, 0), last):
            result = _characteristics(values, daily, market, month_rows, i)
            if result is None:
                continue
            cols, z = result
            start = values[month_rows[i], cols]
            end = values[month_rows[i + 1], cols]
            valid = np.isfinite(end) & (end > 0.0)
            if int(valid.sum()) < MIN_STOCKS:
                continue
            next_return = end[valid] / start[valid] - 1.0
            design = np.column_stack([np.ones(len(next_return)), z[valid]])
            coef = np.linalg.lstsq(design, next_return, rcond=None)[0]
            slopes.append(coef[1:])

        if len(slopes) < MIN_REGRESSIONS:
            return {}

        current = _characteristics(values, daily, market, month_rows, last)
        if current is None:
            return {}
        cols, z = current
        forecast = z @ np.mean(slopes, axis=0)

        n_side = len(cols) // FRACTION
        if n_side == 0:
            return {}

        tickers = [prices.columns[c] for c in cols]
        ranked = sorted(zip(tickers, forecast), key=lambda item: (-item[1], item[0]))
        size = float(ROUNDING_GUARD / n_side)

        target = {ticker: size for ticker, _ in ranked[:n_side]}
        target.update({ticker: -size for ticker, _ in ranked[-n_side:]})
        return target

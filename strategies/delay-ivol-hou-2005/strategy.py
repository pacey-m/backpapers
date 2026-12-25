"""Idiosyncratic volatility spread among slow-to-react stocks.

Paper: Hou, K. and Moskowitz, T. J. (2005), "Market Frictions, Price Delay, and
the Cross-Section of Expected Returns", Review of Financial Studies 18(3),
981-1020. doi:10.1093/rfs/hhi023

Rules (meta.json "rules"):
1. Decide on the last session of each month. The formation date is the last
   session of the most recent June on or before the decision date (the decision
   date itself at the end of June), so the ranking data change once a year.
2. Build weekly returns from Wednesday closes, using the last session on or
   before a Wednesday that is a holiday. The estimation window is the 52 weekly
   returns ending with the last Wednesday on or before the formation date. No
   prices after that Wednesday are used in the regressions.
3. Eligible stocks are the S&P 500 members on the decision date that have all 52
   weekly returns in the window. SPY supplies the market return, including the 4
   weekly returns before the window that are needed for the lags.
4. For each eligible stock, run two ordinary least squares regressions with an
   intercept on the same 52 weeks. The restricted one uses only the same-week SPY
   return. The unrestricted one uses the same-week SPY return and the SPY returns
   of each of the previous 4 weeks.
5. Price delay is D1 = 1 - R2(restricted) / R2(unrestricted), using unadjusted
   R-squared.
6. Residual volatility is the standard deviation of the 52 residuals of the
   restricted (same-week market model) regression.
7. Take the fifth of eligible stocks with the highest D1: the top floor(N/5) of
   N stocks.
8. Rank those delayed stocks by residual volatility. With n delayed stocks, go
   long the floor(n/2) with the highest residual volatility and short the
   floor(n/2) with the lowest. If n is odd, the middle stock is left out.
9. Weight equally within each side: the long side totals +50% of NAV and the
   short side -50% of NAV (gross 100%, net zero). Reset to equal weights at
   every month-end.
10. All other stocks, and SPY, have zero weight. If fewer than 50 stocks are
    eligible, hold nothing.

Implementation notes
* lookback = 500 sessions is the most the index price history allows. At the end
  of May the 57 SPY weekly closes reach back slightly more than 500 sessions, so
  the regressions cannot be run as written. On such dates the stocks already held
  (chosen from the same June formation date) are kept on their side and reset to
  equal weights; holdings that are no longer members are dropped. With nothing
  held on either side, the portfolio is empty.
* Stocks with a missing weekly close are ineligible (nothing is forward-filled).
  Stocks with no return variation or a non-positive unrestricted R2 are skipped
  and do not count towards N.
* Ties are broken by ticker name.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
FORMATION_MONTH = 6
WEDNESDAY = 2
WINDOW_WEEKS = 52
LAGS = 4
MIN_ELIGIBLE = 50
DELAY_FRACTION = 5
SIDE_WEIGHT = 0.5


def _long_short(longs: list[str], shorts: list[str]) -> dict[str, float]:
    """Equal weights within each side, +50% long and -50% short."""
    if not longs or not shorts:
        return {}
    target = {t: SIDE_WEIGHT / len(longs) for t in longs}
    target.update({t: -SIDE_WEIGHT / len(shorts) for t in shorts})
    return target


def _fit(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """OLS of every column of y on x: residuals and unadjusted R-squared."""
    coef = np.linalg.lstsq(x, y, rcond=None)[0]
    resid = y - x @ coef
    total = ((y - y.mean(axis=0)) ** 2).sum(axis=0)
    return resid, 1.0 - (resid ** 2).sum(axis=0) / total


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekly = self._weekly_closes(prices, ctx)
        if weekly is None:
            return self._reset_held(prices, ctx)

        market = weekly[MARKET].to_numpy(dtype=float)
        market_ret = market[1:] / market[:-1] - 1.0

        # Stocks need the 53 closes that give the 52 returns of the window.
        stocks = sorted(t for t in prices.columns if t != MARKET)
        closes = weekly[stocks].iloc[-(WINDOW_WEEKS + 1):]
        closes = closes.loc[:, closes.notna().all(axis=0) & (closes > 0).all(axis=0)]
        values = closes.to_numpy(dtype=float)
        returns = values[1:] / values[:-1] - 1.0
        varies = np.ptp(returns, axis=0) > 0.0
        returns = returns[:, varies]
        names = closes.columns[varies]
        if len(names) < MIN_ELIGIBLE:
            return {}

        # Column k holds the market return k weeks before each week of the window.
        lagged = np.column_stack(
            [market_ret[LAGS - k:LAGS - k + WINDOW_WEEKS] for k in range(LAGS + 1)]
        )
        x_full = np.column_stack([np.ones(WINDOW_WEEKS), lagged])
        x_restricted = x_full[:, :2]
        resid, r2_restricted = _fit(x_restricted, returns)
        _, r2_full = _fit(x_full, returns)

        valid = r2_full > 0.0
        names = names[valid]
        if len(names) < MIN_ELIGIBLE:
            return {}
        delay = pd.Series(1.0 - r2_restricted[valid] / r2_full[valid], index=names)
        residual_vol = pd.Series(resid[:, valid].std(axis=0, ddof=1), index=names)

        # names are in ticker order, so stable sorts break ties by ticker.
        ranked = delay.sort_values(ascending=False, kind="stable")
        delayed = sorted(ranked.index[:len(ranked) // DELAY_FRACTION])
        by_vol = residual_vol[delayed].sort_values(ascending=False, kind="stable")
        half = len(by_vol) // 2
        return _long_short(list(by_vol.index[:half]), list(by_vol.index[-half:]))

    def _weekly_closes(self, prices: pd.DataFrame, ctx: Context) -> pd.DataFrame | None:
        """The 57 Wednesday closes ending at the formation date, or None if short."""
        date = ctx.date
        june_reached = date.month > FORMATION_MONTH or (
            date.month == FORMATION_MONTH and ctx.is_month_end
        )
        year = date.year if june_reached else date.year - 1
        sessions = prices.index
        june = sessions[(sessions.year == year) & (sessions.month == FORMATION_MONTH)]
        if len(june) == 0:
            return None

        formation = june[-1]
        last_wed = formation - pd.Timedelta(days=(formation.day_of_week - WEDNESDAY) % 7)
        wednesdays = pd.date_range(end=last_wed, periods=WINDOW_WEEKS + LAGS + 1, freq="7D")
        # Last session on or before each Wednesday (-1 = before the window).
        rows = sessions.searchsorted(wednesdays, side="right") - 1
        if rows.min() < 0:
            return None
        weekly = prices.iloc[rows]
        if weekly[MARKET].isna().any():
            return None
        return weekly

    def _reset_held(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        """Keep the held names on their side and reset them to equal weights."""
        held = {
            t: w for t, w in ctx.holdings.items() if t in prices.columns and t != MARKET
        }
        longs = sorted(t for t, w in held.items() if w > 0)
        shorts = sorted(t for t, w in held.items() if w < 0)
        return _long_short(longs, shorts)

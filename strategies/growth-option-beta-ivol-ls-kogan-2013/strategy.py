"""Growth-option spreads: low minus high market beta and idiosyncratic volatility.

Paper: Kogan, L. and Papanikolaou, D. (2013), "Firm Characteristics and Stock
Returns: The Role of Investment-Specific Shocks", Review of Financial Studies.
doi:10.1093/rfs/hht026

Rules (meta.json "rules"):
1. Portfolios are formed once a year, at the close of the last NYSE session of
   December (year t), and held unchanged until the next year-end ("no change" on
   all other days). If nothing is held yet, form them at once from the most
   recently completed calendar year.
2. Eligible stocks are the S&P 500 members on the formation date with at least
   50 weekly return observations in year t.
3. Weekly returns are log returns of adjusted closes between the last sessions
   of consecutive weeks, using the weeks of calendar year t only. The market
   return is SPY's weekly log return. The investment-minus-consumption (IMC)
   return is the average weekly log return of XLK and XLI minus the average of
   XLY, XLP and XLV. No risk-free rate is subtracted.
4. Market beta: for each eligible stock, the slope of an OLS regression, with
   intercept, of its weekly returns in year t on the market return alone.
5. Idiosyncratic volatility: for each eligible stock, the standard deviation of
   the residuals from a regression of its weekly returns in year t on an
   intercept, the market return and the IMC return.
6. Beta spread: rank eligible stocks by market beta into deciles. Buy the lowest
   decile and short the highest decile, equal-weighted within each. Each leg is
   50% of NAV.
7. Idiosyncratic volatility spread: rank eligible stocks by idiosyncratic
   volatility into deciles. Buy the lowest decile and short the highest decile,
   equal-weighted within each. Each leg is 50% of NAV.
8. The final weight of each stock is the sum of its weights in the two spreads,
   so opposite positions net out. Gross exposure is at most 200% of NAV and is
   not rescaled. SPY and the sector ETFs always have zero weight. No other
   filter, stop or volatility scaling is applied.

Implementation notes
* Weeks end on Friday. The close used for a week is that of its last session,
  the same date for every ticker; missing prices are not forward-filled. The
  first return of year t is measured from the last close of year t-1, and a
  partial final week counts.
* A stock's regressions use only the weeks where its return, SPY and IMC all
  exist.
* The residual standard deviation is the sample one (ddof = 1).
* Decile size is floor(N / 10) with N eligible stocks; ties are broken by ticker.
* Members are the columns of `prices` on the decision date, other than SPY and
  the sector ETFs.
* When nothing is held outside the year-end (including the engine's forced first
  decision), the previous calendar year is used, with data cut at its last
  session.
* lookback = 500 sessions covers the previous calendar year even for a formation
  late in the following year.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
INVESTMENT = ["XLK", "XLI"]
CONSUMPTION = ["XLY", "XLP", "XLV"]
REFERENCE = [MARKET] + INVESTMENT + CONSUMPTION
MIN_WEEKS = 50
DECILES = 10
LEG = 0.50


def _weekly_log_returns(prices: pd.DataFrame, year: int) -> pd.DataFrame:
    """Weekly log returns dated in `year`."""
    before = prices[prices.index.year < year]
    current = prices[prices.index.year == year]
    week_ends = current[~current.index.to_period("W-FRI").duplicated(keep="last")]
    closes = pd.concat([before.iloc[-1:], week_ends])
    return np.log(closes).diff().iloc[1:]


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "XLK", "XLI", "XLY", "XLP", "XLV"]
    rebalance = "D"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if ctx.date.month == 12 and ctx.is_month_end:
            year = ctx.date.year
        elif not ctx.holdings:
            year = ctx.date.year - 1
        else:
            return None

        returns = _weekly_log_returns(prices, year)
        market = returns[MARKET]
        imc = (returns[INVESTMENT].mean(axis=1, skipna=False)
               - returns[CONSUMPTION].mean(axis=1, skipna=False))
        factors_ok = (market.notna() & imc.notna()).to_numpy()
        x_market = np.column_stack([np.ones(len(returns)), market.to_numpy()])
        x_both = np.column_stack([x_market, imc.to_numpy()])

        beta: dict[str, float] = {}
        ivol: dict[str, float] = {}
        for ticker in sorted(t for t in prices.columns if t not in REFERENCE):
            y = returns[ticker].to_numpy()
            ok = factors_ok & np.isfinite(y)
            if ok.sum() < MIN_WEEKS:
                continue
            market_coef = np.linalg.lstsq(x_market[ok], y[ok], rcond=None)[0]
            both_coef = np.linalg.lstsq(x_both[ok], y[ok], rcond=None)[0]
            beta[ticker] = float(market_coef[1])
            ivol[ticker] = float(np.std(y[ok] - x_both[ok] @ both_coef, ddof=1))

        size = len(beta) // DECILES
        if size == 0:
            return None

        target: dict[str, float] = {}
        for signal in (beta, ivol):
            # Inserted in ticker order, so a stable sort breaks ties by ticker.
            ranked = pd.Series(signal).sort_values(kind="stable").index
            for ticker in ranked[:size]:
                target[ticker] = target.get(ticker, 0.0) + LEG / size
            for ticker in ranked[-size:]:
                target[ticker] = target.get(ticker, 0.0) - LEG / size
        return {t: w for t, w in target.items() if w != 0.0}

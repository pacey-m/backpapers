"""Characteristic-balanced volatility-factor loading spread in S&P 500 stocks.

Paper: Li, X., Sullivan, R. N. and Garcia-Feijoo, L. (2016), "The Low-Volatility
Anomaly: Market Evidence on Systematic Risk vs. Mispricing", Financial Analysts
Journal 72(1). doi:10.2469/faj.v72.n1.6

Rules (meta.json "rules"):
1. Decide at the last session of each month and hold until the next month-end.
   Eligible stocks are the S&P 500 members on the decision date that have a
   market value on that date. A stock's monthly return is the change between
   consecutive month-end adjusted closes.
2. Idiosyncratic volatility (IVOL): for each stock, regress its daily returns in
   excess of the T-bill rate, over the sessions of the month just ended, on an
   intercept, market (VTI return minus T-bill rate), size (IWM return minus IWB
   return) and value (IWD return minus IWF return) (the ETF factor proxies are
   our choice). IVOL is the standard deviation of the residuals. Require at
   least 15 daily returns in the month. The daily T-bill rate is the latest ^IRX
   value divided by 100 and by 252 (our choice).
3. Volatility factor weights, using the decision date's data: sort eligible
   stocks with an IVOL into size terciles by market value and, independently,
   into IVOL terciles (breakpoints from the eligible S&P 500 stocks).
   Value-weight the stocks within each of the nine cells. The factor is the
   equal-weighted average of the three low-IVOL cells minus the equal-weighted
   average of the three high-IVOL cells.
4. Factor history with constant weights: apply the weights of rule 3, fixed as
   of the decision date, to the constituents' monthly returns in each of the
   previous 36 months, ending with the month just ended. In a month where a
   constituent has no return, rescale the weights of the remaining stocks in its
   cell to sum to one (our choice). Use fewer months while less history exists,
   but at least 24.
5. Pre-formation loading: for each stock, run an OLS regression of its monthly
   excess returns on an intercept, the market, size and value factors and the
   volatility factor of rule 4, over those same months (up to 36, at least 24
   returns for the stock). The monthly proxy factors come from the ETFs'
   month-end returns, and the monthly T-bill rate is the ^IRX value at the
   previous month-end divided by 1200 (our choice). The loading is the
   coefficient on the volatility factor.
6. Characteristic groups: split eligible stocks into two size groups at the
   median market value and, independently, into three groups by the month's
   IVOL, which gives six cells.
7. Within each of the six cells, sort the stocks that have a loading into
   quintiles by that loading. Quintile 5 has the highest loading and quintile 1
   the lowest. Weight stocks by market value within each quintile.
8. Hold the equal-weighted combination of the six quintile-5-minus-quintile-1
   spreads: in every cell, buy quintile 5 with total weight +1/6 and short
   quintile 1 with total weight -1/6, for 100% long and 100% short of NAV. If a
   cell has fewer than five stocks with a loading, leave it out and split the
   100% on each side equally over the remaining cells (our choice).

Implementation notes
* expanding = True: the first portfolio needs only 24 monthly returns (about 500
  sessions), and later ones use up to 36 as history builds up. With fewer than
  24 monthly returns the strategy is in cash.
* Month-end closes are the closes on the last session of each calendar month. A
  missing close is not filled, so it gives no return. At the engine's forced
  first decision (not a month-end) the latest close stands in for the month-end.
* The "latest ^IRX value" for a session is that session's value, or the last one
  before it. It is subtracted from stock and VTI returns only, not from the
  IWM-IWB or IWD-IWF spreads.
* Size and IVOL breakpoints (terciles and median) are computed over all eligible
  stocks with an IVOL. A value equal to a breakpoint goes to the lower group.
* Stocks with fewer than 24 returns count in the factor weights but get no
  loading. A factor cell with no stocks or no returns in a month is left out of
  that month's low or high average.
* Quintiles are five groups of near-equal count, ties broken by ticker.
* Each leg is scaled by 1 - 1e-9 so rounding cannot push gross exposure above 2.
* VTI, IWM, IWB, IWD, IWF and ^IRX only build the factors and are never traded.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

EXTRAS = ["VTI", "IWM", "IWB", "IWD", "IWF", "^IRX"]
MIN_DAYS = 15
MIN_MONTHS = 24
MAX_MONTHS = 36
N_QUANTILES = 5
LEG = 1.0 - 1e-9


def _returns(values: np.ndarray) -> np.ndarray:
    """Row-on-row returns; NaN where either price is missing."""
    return values[1:] / values[:-1] - 1.0


def _ols(y: np.ndarray, x: np.ndarray, min_obs: int) -> tuple[np.ndarray, np.ndarray]:
    """OLS of each column of y on x: (coefficients, residual standard deviation)."""
    rows_ok = np.isfinite(x).all(axis=1)
    coef = np.full((x.shape[1], y.shape[1]), np.nan)
    resid_std = np.full(y.shape[1], np.nan)
    for j in range(y.shape[1]):
        ok = rows_ok & np.isfinite(y[:, j])
        if ok.sum() < min_obs:
            continue
        beta = np.linalg.lstsq(x[ok], y[ok, j], rcond=None)[0]
        coef[:, j] = beta
        resid_std[j] = np.std(y[ok, j] - x[ok] @ beta, ddof=1)
    return coef, resid_std


def _mean_available(series: list[np.ndarray], length: int) -> np.ndarray:
    """Equal-weighted average, month by month, of the cells that have a return."""
    total = np.zeros(length)
    count = np.zeros(length)
    for values in series:
        have = np.isfinite(values)
        total += np.where(have, values, 0.0)
        count += have
    return np.divide(total, count, out=np.full(length, np.nan), where=count > 0)


def _value_weighted(returns: np.ndarray, cap: np.ndarray) -> np.ndarray:
    """Value-weighted return by month, reweighted over the stocks with a return."""
    have = np.isfinite(returns)
    weight = np.where(have, cap, 0.0)
    total = weight.sum(axis=1)
    summed = (weight * np.where(have, returns, 0.0)).sum(axis=1)
    return np.divide(summed, total, out=np.full(len(total), np.nan), where=total > 0)


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS", "VTI", "IWM", "IWB", "IWD", "IWF", "^IRX"]
    rebalance = "M"
    lookback = 500
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if ctx.accounts is None:
            return {}

        periods = prices.index.to_period("M")
        month_end_rows = np.flatnonzero(~periods.duplicated(keep="last"))[-(MAX_MONTHS + 1):]
        n_months = len(month_end_rows) - 1
        start = int(np.argmax(np.asarray(periods == periods[-1])))  # first session of this month
        if n_months < MIN_MONTHS or start == 0:
            return {}

        # Eligible stocks, in ticker order so that ties are broken by ticker.
        market_cap = ctx.accounts.market_cap
        members = sorted(t for t in ctx.accounts.tickers if t in prices.columns and t not in EXTRAS)
        cap_all = market_cap.reindex(members).to_numpy(dtype=float)
        eligible = np.isfinite(cap_all) & (cap_all > 0)
        stocks = [t for t, ok in zip(members, eligible) if ok]
        cap = cap_all[eligible]
        if not stocks:
            return {}

        irx = prices["^IRX"].ffill().to_numpy(dtype=float)

        # Rule 2: IVOL from the daily returns of the month just ended.
        etf_daily = _returns(prices[EXTRAS[:5]].iloc[start - 1:].to_numpy(dtype=float))
        rf_daily = irx[start:] / 100.0 / 252.0
        x_daily = np.column_stack([
            np.ones(len(rf_daily)),
            etf_daily[:, 0] - rf_daily,
            etf_daily[:, 1] - etf_daily[:, 2],
            etf_daily[:, 3] - etf_daily[:, 4],
        ])
        stock_daily = _returns(prices[stocks].iloc[start - 1:].to_numpy(dtype=float))
        _, ivol_all = _ols(stock_daily - rf_daily[:, None], x_daily, MIN_DAYS)

        has_ivol = np.isfinite(ivol_all)
        stocks = [t for t, ok in zip(stocks, has_ivol) if ok]
        cap = cap[has_ivol]
        ivol = ivol_all[has_ivol]
        if not stocks:
            return {}

        ivol_group = np.searchsorted(np.quantile(ivol, [1 / 3, 2 / 3]), ivol, side="left")
        size_tercile = np.searchsorted(np.quantile(cap, [1 / 3, 2 / 3]), cap, side="left")

        # Rules 3 and 4: today's nine-cell weights applied to past monthly returns.
        month_end = prices.iloc[month_end_rows]
        monthly = _returns(month_end[stocks].to_numpy(dtype=float))
        low_cells: list[np.ndarray] = []
        high_cells: list[np.ndarray] = []
        for size in range(3):
            for group, cells in ((0, low_cells), (2, high_cells)):
                idx = np.flatnonzero((size_tercile == size) & (ivol_group == group))
                if len(idx):
                    cells.append(_value_weighted(monthly[:, idx], cap[idx]))
        vol_factor = _mean_available(low_cells, n_months) - _mean_available(high_cells, n_months)

        # Rule 5: loadings on the volatility factor.
        etf_monthly = _returns(month_end[EXTRAS[:5]].to_numpy(dtype=float))
        rf_monthly = irx[month_end_rows][:-1] / 1200.0
        x_monthly = np.column_stack([
            np.ones(n_months),
            etf_monthly[:, 0] - rf_monthly,
            etf_monthly[:, 1] - etf_monthly[:, 2],
            etf_monthly[:, 3] - etf_monthly[:, 4],
            vol_factor,
        ])
        coef, _ = _ols(monthly - rf_monthly[:, None], x_monthly, MIN_MONTHS)
        loading = coef[4]

        # Rules 6 and 7: six cells, quintiles by loading within each.
        big = cap > np.median(cap)
        spreads: list[tuple[np.ndarray, np.ndarray]] = []
        for is_big in (False, True):
            for group in range(3):
                idx = np.flatnonzero((big == is_big) & (ivol_group == group) & np.isfinite(loading))
                if len(idx) < N_QUANTILES:
                    continue
                ranked = idx[np.argsort(loading[idx], kind="stable")]
                quintiles = np.array_split(ranked, N_QUANTILES)
                spreads.append((quintiles[-1], quintiles[0]))
        if not spreads:
            return {}

        # Rule 8: equal weight across cells, value weight within each quintile.
        cell_weight = LEG / len(spreads)
        target: dict[str, float] = {}
        for long_idx, short_idx in spreads:
            for idx, sign in ((long_idx, 1.0), (short_idx, -1.0)):
                share = cap[idx] / cap[idx].sum()
                for i, part in zip(idx, share):
                    target[stocks[i]] = float(sign * cell_weight * part)
        return target

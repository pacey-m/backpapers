"""Low minus high idiosyncratic volatility, value-weighted S&P 500 quintiles.

Paper: Li, X., Sullivan, R. N. and García-Feijóo, L. (2016), "The Low-Volatility
Anomaly: Market Evidence on Systematic Risk vs. Mispricing", Financial Analysts
Journal 72(1), 36-47. doi:10.2469/faj.v72.n1.6

Rules (meta.json "rules"):
1. Decide on the last NYSE session of each month. The candidates are the S&P 500
   members on that date that have a positive market value and at least 15 daily
   returns within the calendar month just ending.
2. Build three daily factors from ETF returns (our choice, standing in for the
   Fama-French factors): market = VTI; size = IWM minus IWB; value = the average
   of (IWD minus IWF) and (IWN minus IWO). No risk-free rate is subtracted, since
   over one month it is almost constant and goes into the intercept.
3. For each candidate, regress its daily simple returns of the current calendar
   month on an intercept and the three factors by ordinary least squares, using
   the days on which the stock has a return. Its idiosyncratic volatility is the
   sample standard deviation of the residuals.
4. Rank the candidates by idiosyncratic volatility and split them into five
   groups with equal numbers of stocks. Group 1 has the lowest volatility and
   group 5 the highest.
5. Buy group 1 and sell short group 5. The long side totals +100% of NAV and the
   short side -100% of NAV, so the portfolio is dollar-neutral (not
   beta-neutral). All other stocks and all ETFs have zero weight.
6. Within each side, weight the stocks in proportion to their market value
   (shares outstanding times price) on the decision date (the date of the
   weighting value is our choice).
7. Hold the portfolio for the following month, then rank and rebuild it at the
   next month-end.

Implementation notes
* A daily return is close over previous close, with no forward filling. Only
  sessions on which all seven ETFs have returns are used, and a stock's 15
  returns are counted on those sessions.
* Share classes: each class carries the whole company's market value. Candidates
  with identical SIC code and latest annual filing (period end, filing day,
  assets, equity, net income) are treated as one company, and each class gets an
  equal part of its own market value (value / number of classes). Companies
  without reported assets are never merged.
* Ties in volatility are broken by ticker. The groups are as equal in size as
  possible (np.array_split).
* With fewer than 100 candidates nothing is held.
* The forced initial decision is not a month-end; it uses the returns of its
  calendar month up to that date.
* Each side is scaled to a hair under 100% so that rounding cannot push gross
  exposure above the engine's limit of 2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import Accounts, BaseStrategy, Context

MARKET = "VTI"
LARGE, SMALL = "IWB", "IWM"
VALUE, GROWTH = "IWD", "IWF"
SMALL_VALUE, SMALL_GROWTH = "IWN", "IWO"
ETFS = [MARKET, LARGE, SMALL, VALUE, GROWTH, SMALL_VALUE, SMALL_GROWTH]

MIN_RETURNS = 15
MIN_CANDIDATES = 100
GROUPS = 5
SIDE = 1.0 - 1e-9


def _share_classes(accounts: Accounts, tickers: list[str]) -> pd.Series:
    """Number of tickers in ``tickers`` that belong to the same company as each one."""
    keys = pd.DataFrame(
        {
            "industry": accounts.industry.reindex(tickers),
            "period_end": accounts.annual("period_end").loc[0].reindex(tickers),
            "filed": accounts.annual("filed").loc[0].reindex(tickers),
            "assets": accounts.annual("assets").loc[0].reindex(tickers),
            "equity": accounts.annual("equity").loc[0].reindex(tickers),
            "net_income": accounts.annual("net_income").loc[0].reindex(tickers),
        },
        index=tickers,
    )
    count = pd.Series(1.0, index=tickers)
    known = keys[keys["assets"].notna()]
    if len(known) > 0:
        company = known.groupby(list(known.columns), dropna=False).ngroup()
        count.loc[known.index] = company.map(company.value_counts()).astype(float)
    return count


class Strategy(BaseStrategy):
    universe = ["SP500_ACCOUNTS", "VTI", "IWB", "IWM", "IWD", "IWF", "IWN", "IWO"]
    rebalance = "M"
    lookback = 30

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        dates = prices.index[1:]
        in_month = np.asarray((dates.year == ctx.date.year) & (dates.month == ctx.date.month))

        etf_close = prices[ETFS].to_numpy(dtype=float)
        etf = (etf_close[1:] / etf_close[:-1] - 1.0)[in_month]
        valid = np.isfinite(etf).all(axis=1)
        if valid.sum() < MIN_RETURNS:
            return {}
        market, large, small, value, growth, small_value, small_growth = etf[valid].T
        factors = np.column_stack([
            np.ones(len(market)),
            market,
            small - large,
            0.5 * ((value - growth) + (small_value - small_growth)),
        ])

        # Members with a positive market value, in ticker order (for tie-breaks).
        members = sorted(t for t in prices.columns if t not in ETFS)
        cap = ctx.accounts.market_cap.reindex(members).astype(float)
        cap = cap[np.isfinite(cap) & (cap > 0.0)]
        stocks = list(cap.index)

        close = prices[stocks].to_numpy(dtype=float)
        returns = (close[1:] / close[:-1] - 1.0)[in_month][valid]

        names: list[str] = []
        ivol: list[float] = []
        for j, ticker in enumerate(stocks):
            y = returns[:, j]
            have = np.isfinite(y)
            if have.sum() < MIN_RETURNS:
                continue
            x = factors[have]
            coef = np.linalg.lstsq(x, y[have], rcond=None)[0]
            residual = y[have] - x @ coef
            names.append(ticker)
            ivol.append(float(residual.std(ddof=1)))

        if len(names) < MIN_CANDIDATES:
            return {}

        order = np.argsort(np.array(ivol), kind="stable")
        groups = np.array_split(order, GROUPS)
        company_value = cap.loc[names] / _share_classes(ctx.accounts, names)

        target: dict[str, float] = {}
        for sign, group in ((1.0, groups[0]), (-1.0, groups[-1])):
            side_value = company_value.iloc[group]
            side_weights = side_value / side_value.sum()
            for ticker, weight in side_weights.items():
                target[ticker] = float(sign * SIDE * weight)
        return target

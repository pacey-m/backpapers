"""Technology-factor beta sort (long low, short high) on S&P 500 stocks.

Paper: Arfinto, E. D. (2026), "A Technology Factor in the Indonesian Cross
Section: Sector Return, Beta Compression and the Price of Technology Risk,
2010 to 2025", Prosiding Seminar Nasional Forum Manajemen Indonesia 4.
doi:10.47747/snfmi.v4i1.3843

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date. XLK and SPY serve as
   signals only and always get weight 0.
2. At each month-end, build monthly returns from month-end closes for the last
   30 months, using the available daily history of up to 700 sessions.
3. Market factor MKT = SPY monthly return. Technology factor TECH = XLK monthly
   return minus SPY monthly return.
4. For each stock with at least 24 valid monthly returns in the window, regress
   its monthly return on MKT and TECH with OLS and an intercept. The slope on
   TECH is its technology beta. No risk-free rate is subtracted (a deviation).
5. Drop stocks with missing data. Rank the remaining stocks on the technology
   beta and form quintiles.
6. Go long the lowest-beta quintile with equal weights summing to +1.0, and
   short the highest-beta quintile with equal weights summing to -1.0. All
   other stocks get weight 0.
7. Hold for one month and rebalance at the next month-end. The position is
   always long and short, so the portfolio is dollar neutral with gross
   exposure 2.

Implementation notes
* Month-end closes are the closes on the last session of each calendar month
  in the window (the decision date's close is the latest one; at the forced
  first decision, which is not a month-end, the latest close stands in). The
  last 31 month-end closes give 30 monthly returns. A stock with no price on a
  month-end session has a missing return for the months touching it.
* A stock's regression uses only the months where its return is valid; it needs
  at least 24. The OLS is numpy's least-squares solution.
* Quintiles: stocks are sorted by technology beta (ties broken by ticker) and
  position i of n falls in quintile floor(5 * i / n). Bottom quintile long,
  top quintile short, each equal weighted.
* As suggested by the extraction step, if fewer than 50 stocks qualify the
  portfolio holds nothing (a safeguard; with ~500 members it never binds).
* lookback = 700 sessions (about 33 months) always contains 31 month-ends.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
TECH_ETF = "XLK"
N_MONTHS = 30
MIN_MONTHS = 24
N_QUANTILES = 5
MIN_STOCKS = 50
LEG_WEIGHT = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500", "XLK", "SPY"]
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        # Close on the last session of each calendar month in the window.
        dates = prices.index.to_series()
        last_sessions = dates.groupby(prices.index.to_period("M")).max()
        month_end = prices.loc[last_sessions.values].iloc[-(N_MONTHS + 1):]
        monthly = (month_end / month_end.shift(1) - 1.0).iloc[1:]

        mkt = monthly[MARKET]
        tech = monthly[TECH_ETF] - monthly[MARKET]
        factors_ok = mkt.notna() & tech.notna()

        stocks = [c for c in monthly.columns if c not in (MARKET, TECH_ETF)]
        betas: dict[str, float] = {}
        for ticker in stocks:
            y = monthly[ticker]
            valid = (factors_ok & y.notna() & np.isfinite(y)).to_numpy()
            if int(valid.sum()) < MIN_MONTHS:
                continue
            X = np.column_stack([
                np.ones(int(valid.sum())),
                mkt.to_numpy()[valid],
                tech.to_numpy()[valid],
            ])
            coef = np.linalg.lstsq(X, y.to_numpy()[valid], rcond=None)[0]
            beta = float(coef[2])
            if np.isfinite(beta):
                betas[ticker] = beta

        n = len(betas)
        if n < MIN_STOCKS:
            return {}

        tickers = sorted(betas)
        values = np.array([betas[t] for t in tickers])
        order = np.lexsort((np.array(tickers), values))  # by beta, then ticker
        ranked = [tickers[i] for i in order]
        quintile = [(N_QUANTILES * i) // n for i in range(n)]

        longs = [t for t, q in zip(ranked, quintile) if q == 0]
        shorts = [t for t, q in zip(ranked, quintile) if q == N_QUANTILES - 1]
        if not longs or not shorts:
            return {}

        out: dict[str, float] = {}
        for t in longs:
            out[t] = LEG_WEIGHT / len(longs)
        for t in shorts:
            out[t] = -LEG_WEIGHT / len(shorts)
        return out

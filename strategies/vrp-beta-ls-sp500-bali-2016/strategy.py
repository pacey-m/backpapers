"""Long-short on stock exposure to the variance risk premium (S&P 500).

Paper: Bali, T. G. and Zhou, H. (2016), "Risk, Uncertainty, and Expected
Returns", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109016000417

Rules (meta.json "rules"):
1. Daily VRP proxy: VRP_t = VIX_t^2 minus the annualised realised variance of
   SPY, in the same percent-squared units. Realised variance is the sample
   variance of the last 21 daily SPY log returns times 252, times 10000.
   Define dVRP_t = VRP_t - VRP_{t-1}.
2. At each month-end, take the last 252 sessions of data for the stocks that
   are S&P 500 members on that date. Drop stocks with missing data in the
   window.
3. For each stock, run an OLS regression of its daily returns on a constant,
   the SPY daily return and dVRP. The stock's uncertainty exposure is the
   coefficient on dVRP.
4. Rank stocks by uncertainty exposure. Go long the top quintile with equal
   weights summing to +1.0, and short the bottom quintile with equal weights
   summing to -1.0.
5. All other stocks, SPY and ^VIX get weight 0. Hold until the next month-end
   rebalance, when the weights are recomputed.

Implementation notes
* The window is the 252 sessions passed in (lookback = 252). VRP and dVRP are
  computed inside that window, so the first rows (21 log returns needed for the
  realised variance, plus one for the difference) are NaN and are dropped
  before the regression, leaving about 230 daily observations.
* Stock and SPY returns are simple returns; the realised variance uses SPY log
  returns. ^VIX is forward-filled across single-session gaps only.
* "Missing data" is read strictly: a stock with any NaN (or non-positive) price
  in the window is dropped. A regression needs at least 200 valid observations;
  otherwise no position is taken.
* All stocks share the same observation rows, so one numpy lstsq call solves
  every regression at once.
* Quintile size is floor(N / 5). Ties in exposure are broken by ticker.
* The engine's forced first decision is not a month-end; the same rule is
  applied there with the latest 252 sessions.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
VIX = "^VIX"
WINDOW = 252
RV_WINDOW = 21
MIN_OBS = 200
QUANTILES = 5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "^VIX"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if MARKET not in prices.columns or VIX not in prices.columns:
            return {}
        window = prices.iloc[-WINDOW:]

        # Rule 1: daily VRP proxy and its first difference.
        spy = window[MARKET]
        vix = window[VIX].ffill(limit=1)
        log_ret = np.log(spy / spy.shift(1))
        rv = log_ret.rolling(RV_WINDOW).var(ddof=1) * 252.0 * 10000.0
        vrp = vix ** 2 - rv
        dvrp = vrp.diff()
        mkt_ret = spy.pct_change()

        # Rule 2: members with complete, positive prices over the window.
        stocks = window.drop(columns=[MARKET, VIX])
        complete = stocks.notna().all() & (stocks > 0).all()
        stocks = stocks.loc[:, complete]
        if stocks.shape[1] < QUANTILES:
            return {}
        stock_ret = stocks.pct_change()

        # Rule 3: OLS of stock returns on constant, SPY return and dVRP.
        x = pd.DataFrame({"mkt": mkt_ret, "dvrp": dvrp})
        valid = np.isfinite(x).all(axis=1) & np.isfinite(stock_ret).all(axis=1)
        if int(valid.sum()) < MIN_OBS:
            return {}
        xv = x.loc[valid].to_numpy(dtype=float)
        design = np.column_stack([np.ones(len(xv)), xv])
        y = stock_ret.loc[valid].to_numpy(dtype=float)
        coef, _, _, _ = np.linalg.lstsq(design, y, rcond=None)
        beta = pd.Series(coef[2], index=stocks.columns)
        beta = beta[np.isfinite(beta)]

        # Rule 4: quintile long-short, equal weights, ties broken by ticker.
        n = len(beta)
        q = n // QUANTILES
        if q == 0:
            return {}
        ranked = pd.DataFrame({"beta": beta.to_numpy(), "ticker": beta.index})
        ranked = ranked.sort_values(["beta", "ticker"], ascending=[False, True])
        longs = list(ranked["ticker"].iloc[:q])
        shorts = list(ranked["ticker"].iloc[-q:])

        # Rule 5: everything else (SPY, ^VIX included) is 0.
        w = 1.0 / q
        out: dict[str, float] = {MARKET: 0.0, VIX: 0.0}
        for t in longs:
            out[str(t)] = float(w)
        for t in shorts:
            out[str(t)] = float(-w)
        return out

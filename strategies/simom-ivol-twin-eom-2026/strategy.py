"""Short-Term Idiosyncratic Momentum (SIMOM) as the twin of the low-IVOL anomaly.

Paper: Eom, C. (2026), "Twin Anomalies in the Stock Markets: Idiosyncratic
Volatility and Short-term Idiosyncratic Momentum", SSRN working paper.
doi:10.2139/ssrn.7689878

Rules (meta.json "rules"):
1. On the last session of each month, take the current S&P 500 members. Use the
   22 most recent daily closes, which give 21 daily simple returns, for each
   member and for SPY. Drop members that lack all 22 closes in this window.
2. For each remaining stock, run an OLS regression of its 21 daily returns on
   SPY's 21 daily returns, with an intercept. Compute the 21 daily residuals:
   stock return minus intercept minus beta times SPY return.
3. Compute SIMOM = product over the 21 days of (1 + residual), minus 1, which is
   the geometrically compounded residual return.
4. Rank the stocks by SIMOM. The long leg is the top decile (highest SIMOM) and
   the short leg is the bottom decile (lowest SIMOM). Decile size is
   floor(N/10), with at least 1 stock per leg.
5. Equal-weight each leg: each long stock gets +1/n_long and each short stock
   gets -1/n_short. This gives gross exposure 2 and net exposure 0. SPY weight
   is always 0, and every other stock gets weight 0.
6. Hold the positions until the next month-end rebalance. No cash interest is
   earned.

Implementation notes
* lookback = 22 sessions: exactly the 22 closes the rules use. If fewer than 22
  rows are available, or SPY has a missing close or zero return variance in the
  window, the strategy holds nothing.
* Stocks with any NaN close in the window or zero return variance are skipped.
  If fewer than 20 valid stocks remain, the strategy holds nothing.
* OLS is computed in closed form for all stocks at once: beta = cov(r, m) /
  var(m), alpha = mean(r) - beta * mean(m). Residuals are not demeaned or
  rescaled further.
* Ties in SIMOM are broken by ticker (alphabetical) in both legs.
* The engine's forced first decision is not a month-end; the same rule is
  applied to the latest 22 closes there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
WINDOW_CLOSES = 22
DECILE = 10
MIN_STOCKS = 20


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = WINDOW_CLOSES

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW_CLOSES or MARKET not in prices.columns:
            return {}
        window = prices.iloc[-WINDOW_CLOSES:]
        if window[MARKET].isna().any():
            return {}

        stocks = [c for c in window.columns if c != MARKET]
        closes = window[stocks]
        closes = closes.loc[:, closes.notna().all(axis=0) & (closes > 0).all(axis=0)]

        rets = (closes / closes.shift(1) - 1.0).iloc[1:]
        mkt = (window[MARKET] / window[MARKET].shift(1) - 1.0).iloc[1:]

        m = mkt.to_numpy(dtype=float)
        r = rets.to_numpy(dtype=float)
        m_dev = m - m.mean()
        var_m = float((m_dev ** 2).sum())
        if not np.isfinite(var_m) or var_m <= 0.0:
            return {}

        r_mean = r.mean(axis=0)
        r_dev = r - r_mean
        stock_var = (r_dev ** 2).sum(axis=0)
        beta = (m_dev[:, None] * r_dev).sum(axis=0) / var_m
        alpha = r_mean - beta * m.mean()
        resid = r - alpha[None, :] - beta[None, :] * m[:, None]
        simom = np.prod(1.0 + resid, axis=0) - 1.0

        valid = (stock_var > 0.0) & np.isfinite(simom)
        table = pd.DataFrame(
            {"ticker": list(rets.columns), "simom": simom}
        ).loc[valid]
        n = len(table)
        if n < MIN_STOCKS:
            return {}

        k = max(1, n // DECILE)
        longs = table.sort_values(["simom", "ticker"], ascending=[False, True])["ticker"].iloc[:k]
        shorts = table.sort_values(["simom", "ticker"], ascending=[True, True])["ticker"].iloc[:k]

        out: dict[str, float] = {}
        for t in longs:
            out[str(t)] = 1.0 / k
        for t in shorts:
            out[str(t)] = -1.0 / k
        return out

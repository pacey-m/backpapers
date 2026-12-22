"""Underreaction composite long-short among low-attention S&P 500 stocks.

Paper: Chen, X., He, W., Tao, L. and Yu, J. (2022), "Attention and
Underreaction-Related Anomalies", Management Science.
doi:10.1287/mnsc.2022.4332

Rules (meta.json "rules"):
1. Rebalance at each month-end using the adjusted closes of that day's S&P 500
   members. Drop stocks with fewer than 252 sessions of history.
2. Build an equal-weighted market return series as the cross-sectional mean of
   daily returns of the current members.
3. Attention proxy: for each stock, compute the R-squared of its daily returns
   on the equal-weighted market return over the last 250 sessions. Low
   attention = the 50% of stocks with the lowest R-squared. Only these stocks
   are eligible.
4. Momentum signal: the return from t-252 to t-21 sessions (12-1 momentum).
   52-week-high signal: the close divided by the maximum close over the last
   252 sessions.
5. Composite score = average of the cross-sectional percentile ranks of the two
   signals, computed among the eligible stocks.
6. Long the top 20% of eligible stocks by composite score and short the bottom
   20%, equal-weighted within each leg. The long leg totals +0.5 and the short
   leg totals -0.5, so gross exposure is 1.0 and the portfolio is dollar-neutral.
7. Hold until the next month-end, then recompute everything.

Implementation notes
* lookback = 253 rows: the close at t-252 sessions is row -253 and t is row -1.
  "At least 252 sessions of history" is read as a complete 253-row price window
  (252 daily returns); stocks with any NaN or non-positive price in the window
  are dropped.
* The market series is the equal-weighted mean of daily returns of the members
  that pass the history filter (so it is NaN-free).
* R-squared is the squared correlation of the stock's last 250 daily returns
  with the market's; stocks with zero return variance are dropped.
* Low attention = the floor(n/2) stocks with the lowest R-squared; legs are
  floor(20% of eligible) stocks each. Ties are broken by ticker.
* Percentile ranks use pandas rank(pct=True) with average ties.
* Per the extraction notes, if fewer than 50 stocks are eligible (or a leg would
  be empty) the strategy holds no positions.
* The engine's forced first decision is not a month-end; the same rules apply
  using its latest close.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_START = 252      # sessions back for the start of the momentum window
MOM_SKIP = 21        # sessions skipped at the end (12-1 momentum)
HIGH_WINDOW = 252    # 52-week-high window
R2_WINDOW = 250      # sessions for the attention regression
LOW_ATTENTION_FRAC = 0.5
LEG_FRAC = 0.2
LEG_WEIGHT = 0.5
MIN_ELIGIBLE = 50


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = MOM_START + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-(MOM_START + 1):]
        if len(window) < MOM_START + 1:
            return {}
        complete = window.notna().all() & (window > 0).all()
        window = window.loc[:, complete]
        if window.shape[1] < 2:
            return {}

        tickers = list(window.columns)
        p = window.to_numpy(dtype=float)
        rets = p[1:] / p[:-1] - 1.0
        mkt = rets.mean(axis=1)

        r = rets[-R2_WINDOW:]
        m = mkt[-R2_WINDOW:]
        rd = r - r.mean(axis=0)
        md = m - m.mean()
        cov = (rd * md[:, None]).sum(axis=0)
        var_r = (rd ** 2).sum(axis=0)
        var_m = float((md ** 2).sum())
        if var_m <= 0.0:
            return {}
        with np.errstate(divide="ignore", invalid="ignore"):
            r2 = np.where(var_r > 0.0, cov ** 2 / (var_r * var_m), np.nan)

        df = pd.DataFrame({
            "ticker": tickers,
            "r2": r2,
            "mom": p[-(MOM_SKIP + 1)] / p[-(MOM_START + 1)] - 1.0,
            "high": p[-1] / p[-HIGH_WINDOW:].max(axis=0),
        })
        df = df[np.isfinite(df["r2"]) & np.isfinite(df["mom"]) & np.isfinite(df["high"])]

        n_eligible = int(len(df) * LOW_ATTENTION_FRAC)
        eligible = df.sort_values(["r2", "ticker"]).iloc[:n_eligible].copy()
        if len(eligible) < MIN_ELIGIBLE:
            return {}

        eligible["score"] = (
            eligible["mom"].rank(pct=True) + eligible["high"].rank(pct=True)
        ) / 2.0
        n_leg = int(len(eligible) * LEG_FRAC)
        if n_leg < 1:
            return {}
        ranked = eligible.sort_values(["score", "ticker"], ascending=[False, True])
        longs = list(ranked["ticker"].iloc[:n_leg])
        shorts = list(ranked["ticker"].iloc[-n_leg:])

        out: dict[str, float] = {t: LEG_WEIGHT / len(longs) for t in longs}
        for t in shorts:
            out[t] = -LEG_WEIGHT / len(shorts)
        return {t: float(w) for t, w in out.items()}

"""Short-term reversal within low-comovement (distress-proxy) stocks.

Paper: Cheng, Z. J., Fang, J. and Huang, S. (2026), "Financial distress and
stock comovement", Journal of Management Analytics.
doi:10.1080/23270012.2026.2738149

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date. Decisions are made on
   the last session of each month.
2. For each member with a full history, regress its daily returns on SPY daily
   returns over the last 250 sessions and record the R^2 of the regression.
3. Keep the third of members with the lowest R^2 (the low-comovement bucket,
   the distress proxy).
4. Within that bucket, compute each stock's total return over the last 21
   sessions.
5. Go long the 20% of the bucket with the lowest 21-session return,
   equal-weighted, with a total long weight of 1.0.
6. Go short the 20% of the bucket with the highest 21-session return,
   equal-weighted, with a total short weight of -1.0.
7. Hold until the next month-end, when everything is recomputed. The portfolio
   is dollar-neutral with gross exposure 2.0. SPY has weight 0.

Implementation notes
* Simple daily returns over the last 251 closes (250 returns). A stock "has a
  full history" when it has no missing price in those 251 rows; others are
  skipped. Stocks with zero return variance (undefined R^2) are skipped too.
* R^2 of a univariate regression with intercept = squared correlation with SPY.
* Bucket size = round(n / 3); each leg = max(5, round(0.2 * bucket)).
* If fewer than 60 stocks qualify, return None: the previous weights are kept
  (on the first decision nothing is held, so the portfolio stays flat).
* Ties in R^2 and in the 21-session return are broken by ticker.
* The engine's forced first decision is not a month-end; the same rules apply.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
REG_WINDOW = 250
REV_WINDOW = 21
BUCKET_FRAC = 1.0 / 3.0
LEG_FRAC = 0.20
MIN_LEG = 5
MIN_STOCKS = 60
LEG_WEIGHT = 1.0


def _pick(values: pd.Series, n: int, ascending: bool) -> list[str]:
    frame = pd.DataFrame({"v": values.to_numpy(), "t": values.index.astype(str)})
    frame = frame.sort_values(["v", "t"], ascending=[ascending, True], kind="mergesort")
    return frame["t"].iloc[:n].tolist()


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if MARKET not in prices.columns or len(prices) < REG_WINDOW + 1:
            return None
        window = prices.iloc[-(REG_WINDOW + 1):]
        if window[MARKET].isna().any():
            return None
        stocks = window.drop(columns=[MARKET])
        stocks = stocks.loc[:, stocks.notna().all()]

        rets = (stocks / stocks.shift(1) - 1.0).iloc[1:]
        mkt = (window[MARKET] / window[MARKET].shift(1) - 1.0).iloc[1:]

        x = mkt - mkt.mean()
        y = rets - rets.mean()
        cov = y.mul(x, axis=0).sum()
        var_x = float((x ** 2).sum())
        var_y = (y ** 2).sum()
        if var_x <= 0.0:
            return None
        r2 = (cov ** 2) / (var_y * var_x)
        r2 = r2.replace([np.inf, -np.inf], np.nan).dropna()

        rev = stocks.iloc[-1] / stocks.iloc[-(REV_WINDOW + 1)] - 1.0
        rev = rev.replace([np.inf, -np.inf], np.nan).dropna()
        r2 = r2[r2.index.isin(rev.index)]

        n = len(r2)
        if n < MIN_STOCKS:
            return None

        bucket_size = int(round(n * BUCKET_FRAC))
        bucket = _pick(r2, bucket_size, ascending=True)
        leg = max(MIN_LEG, int(round(bucket_size * LEG_FRAC)))
        if 2 * leg > len(bucket):
            return None

        bucket_rev = rev[bucket]
        longs = _pick(bucket_rev, leg, ascending=True)
        shorts = _pick(bucket_rev, leg, ascending=False)

        out: dict[str, float] = {}
        for t in longs:
            out[t] = LEG_WEIGHT / leg
        for t in shorts:
            out[t] = -LEG_WEIGHT / leg
        return out

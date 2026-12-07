"""Momentum and low-risk factor portfolio within financial stocks.

Paper: Baltussen, G., Moin, A., van Vliet, B. and Vidojevic, M. (2026),
"The Omitted Sector: Factor Investing in Financials", The Journal of Portfolio
Management. doi:10.3905/jpm.2026.093

Rules (meta.json "rules"):
1. Rebalance at each month-end close.
2. Eligible stocks are the S&P 500 members on the decision date that have a
   valid adjusted close on that date and complete prices over the last 253
   sessions.
3. Sector proxy: compute daily simple returns over the last 252 sessions.
   Define the financial-sector excess return as the XLF daily return minus the
   SPY daily return. For each eligible stock, compute the correlation of its
   own daily return minus the SPY daily return with this financial excess
   return.
4. Keep the 75 stocks with the highest correlation as the financial universe
   for this month.
5. Momentum signal: the return from the close 252 sessions ago to the close 21
   sessions ago (12-1 month momentum).
6. Risk signal: the standard deviation of daily returns over the last 252
   sessions.
7. Within the 75-stock financial universe, standardise each signal
   cross-sectionally as (x - mean) / std. The composite score is the average
   of the momentum z-score and the negative of the volatility z-score.
8. Rank stocks by the composite score. Go long the top third (25 stocks) and
   short the bottom third (25 stocks).
9. Weight the long side equally at +0.5/25 of NAV per stock and the short side
   equally at -0.5/25 of NAV per stock. Gross exposure is 1.0 and net exposure
   is 0. No cash is otherwise invested.
10. SPY and XLF always have weight 0. A stock that leaves the index is not held
    after the next rebalance; until then its weight is carried.

Implementation notes
* The signal window is the last 253 prices (252 daily returns). With fewer
  than 253 rows, or if SPY/XLF lack complete prices, the strategy holds nothing.
* A stock is eligible only if all 253 prices in the window are present.
  Stocks with zero return variance (undefined correlation) are dropped.
* Close "252 sessions ago" is the first row of the window; close "21 sessions
  ago" is the 22nd row from the end.
* Standard deviations (volatility and z-scores) use the sample std (ddof=1).
  A signal with zero cross-sectional std gets z-score 0.
* If fewer than 75 stocks are eligible, all are used and each side holds
  floor(n/3) stocks at +/-0.5/floor(n/3) each.
* Ties in correlation and score are broken alphabetically by ticker.
* Exits from the index are handled by the engine (sold at the next decision).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW_PRICES = 253      # 252 daily returns
SKIP = 21                # momentum skips the last 21 sessions
N_FIN = 75               # size of the financial universe
SIDE_GROSS = 0.5         # NAV per side
SIGNAL_TICKERS = ("SPY", "XLF")


def _zscore(x: pd.Series) -> pd.Series:
    sd = float(x.std(ddof=1))
    if not np.isfinite(sd) or sd <= 0.0:
        return pd.Series(0.0, index=x.index)
    return (x - x.mean()) / sd


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "XLF"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {"SPY": 0.0, "XLF": 0.0}
        if len(prices) < WINDOW_PRICES:
            return out
        if "SPY" not in prices.columns or "XLF" not in prices.columns:
            return out

        window = prices.iloc[-WINDOW_PRICES:]
        if window[["SPY", "XLF"]].isna().any().any():
            return out

        stocks = [c for c in window.columns if c not in SIGNAL_TICKERS]
        stock_px = window[stocks]
        stock_px = stock_px.loc[:, stock_px.notna().all()]
        if stock_px.shape[1] == 0:
            return out

        rets = stock_px.pct_change().iloc[1:]
        spy_r = window["SPY"].pct_change().iloc[1:]
        xlf_r = window["XLF"].pct_change().iloc[1:]

        fin_ex = xlf_r - spy_r
        fin_dm = (fin_ex - fin_ex.mean()).to_numpy()
        fin_ss = float((fin_dm ** 2).sum())
        if fin_ss <= 0.0:
            return out

        stock_ex = rets.sub(spy_r, axis=0)
        stock_dm = stock_ex - stock_ex.mean()
        num = stock_dm.mul(fin_dm, axis=0).sum()
        den = np.sqrt((stock_dm ** 2).sum() * fin_ss)
        corr = (num / den.where(den > 0.0)).dropna()
        corr = corr[np.isfinite(corr)]
        if corr.empty:
            return out

        corr_df = pd.DataFrame({"ticker": corr.index, "corr": corr.to_numpy()})
        corr_df = corr_df.sort_values(["corr", "ticker"], ascending=[False, True])
        fin = list(corr_df["ticker"].iloc[:N_FIN])

        n = len(fin)
        k = n // 3
        if k < 1:
            return out

        px = stock_px[fin]
        mom = px.iloc[-1 - SKIP] / px.iloc[0] - 1.0
        vol = rets[fin].std(ddof=1)
        score = (_zscore(mom) - _zscore(vol)) / 2.0

        score_df = pd.DataFrame({"ticker": score.index, "score": score.to_numpy()})
        score_df = score_df.sort_values(["score", "ticker"], ascending=[False, True])
        ranked = list(score_df["ticker"])

        w = SIDE_GROSS / k
        for t in ranked[:k]:
            out[t] = float(w)
        for t in ranked[-k:]:
            out[t] = float(-w)
        return out

"""Beta-hedged low idiosyncratic volatility decile spread.

Paper: Drobetz, W., Hollstein, F., Otto, T. and Prokopczuk, M. (2024),
"Estimating Stock Market Betas via Machine Learning", Journal of Financial and
Quantitative Analysis 60(3), 1074-1110. doi:10.1017/s0022109024000036

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date (point-in-time), plus SPY as
   market proxy and hedge instrument.
2. At each month-end (last session of the month), take the last 252 sessions of
   daily simple returns for each member with a full history, and for SPY.
3. Beta estimate: OLS slope of the stock's daily returns on SPY daily returns
   over the last 252 sessions (1-year rolling beta, a stand-in for the paper's
   ML beta).
4. Idiosyncratic volatility: take the residuals of the market model
   r_i - beta_i * r_SPY for the last 21 sessions and compute their standard
   deviation (the beta is the 252-day one, with no intercept).
5. Rank stocks by idiosyncratic volatility. Long the lowest decile and short the
   highest decile (about 50 stocks each), equal weighted within each leg.
6. Leg sizes: long leg total weight +0.5 and short leg total weight -0.5 of NAV.
7. Hedge: compute the net portfolio beta = sum(w_i * beta_i). Set the SPY weight
   to the negative of that net beta.
8. If the absolute SPY weight would push gross exposure (sum of absolute
   weights) above 2, scale all weights proportionally to keep gross at 2.
9. Hold until the next month-end, then recompute. Trades execute at the next
   session's close. Cash earns nothing.

Implementation notes
* "Full history" = all 253 closes in the window are priced (finite, non-zero
  returns computable), giving 252 valid daily returns; this also guarantees no
  missing values in the last 21 sessions. Stocks failing this are skipped.
* Beta is the OLS slope with an intercept (cov / var over 252 returns). The
  IVOL residual omits the intercept: r_i - beta_i * r_SPY over the last 21
  sessions; standard deviation with ddof=1.
* SPY is the hedge only and is never ranked.
* Decile size k = n // 10 stocks per leg (at least 1), where n is the number of
  eligible stocks. Ties in IVOL are broken by ticker (alphabetical).
* If SPY returns are unusable or fewer than 2 stocks qualify, hold nothing.
* The engine's forced first decision is not a month-end; the same rule is
  applied to the latest close there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
BETA_WINDOW = 252
IVOL_WINDOW = 21
LEG_WEIGHT = 0.5
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if HEDGE not in prices.columns or len(prices) < BETA_WINDOW + 1:
            return {}
        window = prices.iloc[-(BETA_WINDOW + 1):]
        rets = (window / window.shift(1) - 1.0).iloc[1:]

        market = rets[HEDGE].to_numpy(dtype=float)
        if not np.isfinite(market).all():
            return {}
        m_c = market - market.mean()
        var_m = float((m_c ** 2).sum())
        if var_m <= 0.0:
            return {}

        stocks = [c for c in rets.columns if c != HEDGE]
        x = rets[stocks].to_numpy(dtype=float)
        valid = np.isfinite(x).all(axis=0)
        tickers = [t for t, ok in zip(stocks, valid) if ok]
        x = x[:, valid]
        n = len(tickers)
        if n < 2:
            return {}

        x_c = x - x.mean(axis=0)
        beta = (x_c * m_c[:, None]).sum(axis=0) / var_m
        resid = x[-IVOL_WINDOW:] - beta[None, :] * market[-IVOL_WINDOW:, None]
        ivol = resid.std(axis=0, ddof=1)

        table = pd.DataFrame({"ticker": tickers, "ivol": ivol, "beta": beta})
        table = table[np.isfinite(table["ivol"])].sort_values(["ivol", "ticker"])
        n = len(table)
        if n < 2:
            return {}
        k = max(n // 10, 1)
        longs = table.iloc[:k]
        shorts = table.iloc[-k:]

        w: dict[str, float] = {}
        for t in longs["ticker"]:
            w[t] = LEG_WEIGHT / k
        for t in shorts["ticker"]:
            w[t] = -LEG_WEIGHT / k

        net_beta = float(
            (LEG_WEIGHT / k) * longs["beta"].sum() - (LEG_WEIGHT / k) * shorts["beta"].sum()
        )
        w[HEDGE] = -net_beta

        gross = sum(abs(v) for v in w.values())
        if gross > MAX_GROSS:
            scale = MAX_GROSS / gross
            w = {t: v * scale for t, v in w.items()}
        return {t: float(v) for t, v in w.items()}

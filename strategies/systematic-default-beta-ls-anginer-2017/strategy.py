"""Systematic default risk exposure long-short (credit beta proxy).

Paper: Anginer, D. and Yildizhan, C. (2017), "Is There a Distress Risk Anomaly?
Pricing of Systematic Default Risk in the Cross-section of Equity Returns",
Review of Finance. doi:10.1093/rof/rfx044

Rules (meta.json "rules"):
1. Decide at the last session of each month. Use the daily adjusted closes of
   the S&P 500 members on that date, plus SPY, HYG and IEF.
2. Compute daily simple returns over the last 252 sessions. Define the credit
   factor as HYG return minus IEF return, and the market factor as the SPY return.
3. For each stock with at least 240 valid returns in the window, run an OLS
   regression of its daily return on a constant, the market factor and the
   credit factor. The stock's credit beta is the coefficient on the credit factor.
4. Rank stocks by credit beta. Go long the top quintile with equal weights
   summing to +1.0, and short the bottom quintile with equal weights summing to
   -1.0. All other stocks, SPY, HYG and IEF get weight 0.
5. Hold until the next month-end rebalance. Total gross exposure is 2.0 and net
   exposure is 0.

Implementation notes
* Returns are p_t / p_{t-1} - 1 over the last 253 closes (252 returns), with no
  forward filling; a return is valid only if it and all three factor returns are
  finite. Each stock's OLS uses its own valid days (np.linalg.lstsq).
* Stocks with fewer than 240 valid returns are dropped. If fewer than 50 stocks
  remain, the strategy holds nothing (all weights 0).
* Quintile size is floor(n / 5) of the n valid stocks. Ties in credit beta are
  broken by ticker (alphabetical) so the result is deterministic.
* The engine's forced first decision is not a month-end; the same rules are
  applied to the window ending on that date.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
MIN_VALID = 240
MIN_STOCKS = 50
QUANTILES = 5
FACTOR_TICKERS = ("SPY", "HYG", "IEF")


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "HYG", "IEF"]
    rebalance = "M"
    lookback = WINDOW + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {t: 0.0 for t in FACTOR_TICKERS if t in prices.columns}
        if any(t not in prices.columns for t in FACTOR_TICKERS):
            return out

        window = prices.iloc[-(WINDOW + 1):]
        rets = (window / window.shift(1) - 1.0).iloc[1:]
        values = rets.to_numpy(dtype=float)
        cols = list(rets.columns)

        mkt = rets["SPY"].to_numpy(dtype=float)
        credit = rets["HYG"].to_numpy(dtype=float) - rets["IEF"].to_numpy(dtype=float)
        factor_ok = np.isfinite(mkt) & np.isfinite(credit)
        X_full = np.column_stack([np.ones(len(mkt)), mkt, credit])

        betas: list[tuple[float, str]] = []
        for j, ticker in enumerate(cols):
            if ticker in FACTOR_TICKERS:
                continue
            y = values[:, j]
            ok = factor_ok & np.isfinite(y)
            if int(ok.sum()) < MIN_VALID:
                continue
            coef = np.linalg.lstsq(X_full[ok], y[ok], rcond=None)[0]
            beta = float(coef[2])
            if math.isfinite(beta):
                betas.append((beta, ticker))

        n = len(betas)
        if n < MIN_STOCKS:
            return out

        k = n // QUANTILES
        ranked = sorted(betas, key=lambda bt: (-bt[0], bt[1]))  # highest beta first
        longs = [t for _, t in ranked[:k]]
        shorts = [t for _, t in ranked[-k:]]
        for t in longs:
            out[t] = 1.0 / k
        for t in shorts:
            out[t] = -1.0 / k
        return out

"""Broker-dealer factor beta long-short (price proxy for intermediary leverage).

Paper: Adrian, T., Etula, E. M. and Muir, T. (2014), "Financial Intermediaries
and the Cross-Section of Asset Returns", Journal of Finance 69(6), 2557-2596.
doi:10.1111/jofi.12189

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. IAI (iShares U.S.
   Broker-Dealers ETF) and SPY are used only for the signal and always get
   weight 0.
2. Decision date: last session of each month.
3. Take the last 250 sessions of daily simple returns for each stock, IAI and
   SPY. Require at least 240 valid observations for a stock, otherwise skip it.
4. Factor: f = IAI return minus SPY return (broker-dealer return net of the
   market).
5. For each stock, run an OLS regression of the stock's daily return on a
   constant, the SPY return and f over the window. The stock's signal is the
   coefficient on f.
6. Rank stocks by this coefficient. Go long the top 20% (equal weight, total
   +0.5 of NAV) and short the bottom 20% (equal weight, total -0.5 of NAV).
   Gross exposure is 1 and net exposure is 0.
7. Hold until the next month-end, when the ranking is recomputed and weights
   are reset. No other cash use.

Implementation notes
* Daily returns are close-to-close simple returns computed without filling
  gaps; the window is the last 250 returns (251 prices). A stock's regression
  uses only the sessions where its return, SPY's and IAI's are all valid
  (rows with missing returns are dropped), and needs at least 240 of them.
* OLS is solved with numpy.linalg.lstsq.
* Each leg holds int(0.2 * N) stocks (at least 1), N = stocks with a valid
  signal. Ties are broken by ticker so the result is deterministic.
* From the extraction notes: if fewer than 50 stocks have a valid signal, hold
  no positions (with ~500 members this should not occur in practice).
* The engine's forced first decision is not a month-end; the same rule is
  applied on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 250
MIN_OBS = 240
QUANTILE = 0.20
LEG_WEIGHT = 0.5
MIN_STOCKS = 50
FACTOR_ETF = "IAI"
MARKET = "SPY"


class Strategy(BaseStrategy):
    universe = ["SP500", "IAI", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out: dict[str, float] = {FACTOR_ETF: 0.0, MARKET: 0.0}

        rets = (prices / prices.shift(1) - 1.0).iloc[-WINDOW:]
        mkt = rets[MARKET].to_numpy(dtype=float)
        fac = rets[FACTOR_ETF].to_numpy(dtype=float) - mkt
        base_ok = np.isfinite(mkt) & np.isfinite(fac)
        X = np.column_stack([np.ones(len(mkt)), mkt, fac])

        signals: list[tuple[float, str]] = []
        for ticker in prices.columns:
            if ticker in (FACTOR_ETF, MARKET):
                continue
            y = rets[ticker].to_numpy(dtype=float)
            ok = base_ok & np.isfinite(y)
            if int(ok.sum()) < MIN_OBS:
                continue
            coef = np.linalg.lstsq(X[ok], y[ok], rcond=None)[0]
            beta_f = float(coef[2])
            if np.isfinite(beta_f):
                signals.append((beta_f, str(ticker)))

        n = len(signals)
        if n < MIN_STOCKS:
            return out

        n_leg = max(1, int(n * QUANTILE))
        ranked = sorted(signals, key=lambda s: (-s[0], s[1]))
        longs = [t for _, t in ranked[:n_leg]]
        shorts = [t for _, t in sorted(signals, key=lambda s: (s[0], s[1]))[:n_leg]]

        for t in longs:
            out[t] = LEG_WEIGHT / n_leg
        for t in shorts:
            out[t] = -LEG_WEIGHT / n_leg
        return out

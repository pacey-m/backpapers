"""Market-relative 5-day ranking long-short (proxy for Bi-LSTM-Attention).

Paper: Kothapalli, R. C. (2026), "Market-Relative Return Forecasting for Indian
Equities with an Explainable Bi-LSTM-Attention Model", SSRN working paper.
doi:10.2139/ssrn.7817598

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, using adjusted daily closes.
2. Every session, compute each stock's 5-session simple return, from the close
   5 sessions ago to today's close.
3. Subtract the cross-sectional mean of these 5-session returns across all
   members with valid data to get the market-relative return.
4. Rank stocks by relative return. Go long the 10% with the lowest relative
   return, equal-weighted, and short the 10% with the highest, equal-weighted.
5. Weights: +0.5 total on the long side and -0.5 total on the short side, so
   gross exposure is 1.0 and the portfolio is dollar-neutral. The rest is cash.
6. Rebalance daily to the new target weights. Stocks with missing data in the
   window are excluded.

Implementation notes
* A stock is "valid" when all of its last 6 closes (today and the 5 sessions
  before) are present and positive, so that its 5-session return is finite.
* Decile size = max(1, round(0.1 * number of valid stocks)), with halves rounded
  up (computed exactly as (N + 5) // 10). If fewer than 50 stocks are valid, the
  strategy holds nothing.
* Each leg's weight per stock is 0.5 divided by the number of stocks in that leg.
* Ties in the ranking are broken by ticker name so the result is deterministic.
  Subtracting the cross-sectional mean does not change the ranking; it is kept
  so that the code follows the rules literally.
* The universe is the index only ("SP500"), so every column of ``prices`` is a
  member stock.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 5
MIN_VALID = 50
LEG_GROSS = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = 10

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < WINDOW + 1:
            return {}
        window = prices.iloc[-(WINDOW + 1):]
        valid = window.notna().all() & (window > 0).all()
        tickers = [t for t in window.columns if bool(valid[t])]
        if len(tickers) < MIN_VALID:
            return {}

        last = window.iloc[-1][tickers].astype(float)
        first = window.iloc[0][tickers].astype(float)
        ret = last / first - 1.0
        ret = ret[np.isfinite(ret.to_numpy())]
        n_valid = len(ret)
        if n_valid < MIN_VALID:
            return {}

        relative = ret - ret.mean()
        ranked = pd.DataFrame({"ticker": relative.index.astype(str), "rel": relative.to_numpy()})
        ranked = ranked.sort_values(["rel", "ticker"], kind="mergesort").reset_index(drop=True)

        n_leg = max(1, (n_valid + 5) // 10)
        longs = ranked["ticker"].iloc[:n_leg].tolist()
        shorts = ranked["ticker"].iloc[-n_leg:].tolist()

        w_long = LEG_GROSS / len(longs)
        w_short = -LEG_GROSS / len(shorts)
        out: dict[str, float] = {t: float(w_long) for t in longs}
        for t in shorts:
            out[t] = float(w_short)
        return out

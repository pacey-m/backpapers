"""Disposition-effect momentum in retail-heavy stocks (price proxy).

Paper: Hur, J., Pritamani, M. and Sharma, V. (2010), "Momentum and the
Disposition Effect: The Role of Individual Investors", Financial Management.
doi:10.1111/j.1755-053x.2010.01107.x

Rules (meta.json "rules"):
1. Universe: S&P 500 members on the decision date, using adjusted daily closes.
   Rebalance at the last session of each month.
2. Drop stocks with fewer than 250 sessions of history.
3. Reference price proxy: RP = mean of the last 250 daily closes
   (equal-weighted, because volume is unavailable).
4. Overhang signal: CGO = (P_t - RP) / P_t, where P_t is the latest close.
5. Retail-presence proxy: the standard deviation of daily returns over the last
   60 sessions. Keep only the stocks in the top half of this volatility measure
   on the decision date.
6. Among the kept stocks, rank by CGO. Go long the top quintile and short the
   bottom quintile.
7. Weights: equal-weighted, long leg totalling +1.0 and short leg totalling
   -1.0, so gross exposure is 2.
8. Hold until the next month-end rebalance.

Implementation notes
* "250 sessions of history" means the 250 most recent closes are all priced;
  stocks with any NaN in that window are skipped (extraction notes).
* Volatility uses the 60 daily returns from the last 61 closes (sample std).
  "Top half" is by count: the floor(n/2) most volatile stocks, ties broken by
  ticker.
* Quintiles are by count: q = max(floor(k/5), 1) stocks per leg, where k is the
  number of kept stocks; CGO ties are broken by ticker.
* If fewer than 25 stocks remain after the volatility filter (or the window is
  shorter than 250 sessions), return None (no change), per the extraction notes.
* The engine's forced first decision is not a month-end; the latest close is
  used there as P_t like on any other decision date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

RP_WINDOW = 250
VOL_WINDOW = 60
MIN_KEPT = 25
LEG_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < RP_WINDOW:
            return None
        window = prices.iloc[-RP_WINDOW:]
        valid = window.columns[window.notna().all().to_numpy()]
        hist = window[valid]
        if hist.shape[1] == 0:
            return None

        last = hist.iloc[-1]
        rp = hist.mean()
        cgo = (last - rp) / last.where(last > 0)
        rets = hist.iloc[-(VOL_WINDOW + 1):].pct_change().iloc[1:]
        vol = rets.std()

        df = pd.DataFrame({
            "ticker": [str(t) for t in hist.columns],
            "vol": vol.to_numpy(dtype=float),
            "cgo": cgo.to_numpy(dtype=float),
        })
        df = df[np.isfinite(df["vol"]) & np.isfinite(df["cgo"])]

        n_half = len(df) // 2
        kept = df.sort_values(["vol", "ticker"], ascending=[False, True]).head(n_half)
        if len(kept) < MIN_KEPT:
            return None

        q = max(len(kept) // 5, 1)
        ranked = kept.sort_values(["cgo", "ticker"], ascending=[False, True])
        longs = list(ranked["ticker"].iloc[:q])
        shorts = list(ranked["ticker"].iloc[-q:])

        out: dict[str, float] = {}
        for t in longs:
            out[t] = LEG_GROSS / len(longs)
        for t in shorts:
            out[t] = -LEG_GROSS / len(shorts)
        return out

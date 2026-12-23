"""Momentum 50 (risk-adjusted) versus parent index, SPY-hedged.

Paper: Joshi, A. (2026), "Nifty500 Momentum 50 versus BSE 500 Momentum 50 - a
comparative study", Zenodo. doi:10.5281/zenodo.25487788

Rules (meta.json "rules"):
1. At each month-end, take the current S&P 500 members that have at least 273
   sessions of history.
2. For each stock compute the 6-month return (close 21 sessions ago divided by
   close 147 sessions ago, minus 1) and the 12-month return (close 21 sessions
   ago divided by close 252 sessions ago, minus 1). The last month is skipped.
3. Compute the stock's daily return standard deviation over the last 252
   sessions, annualised.
4. Risk-adjusted momentum score for each of the 6- and 12-month horizons =
   return divided by annualised volatility. Z-score each horizon across stocks
   and average the two z-scores.
5. Select the 50 stocks with the highest average z-score.
6. Weight each selected stock in proportion to max(z,0)+1, using the stock's own
   average z-score, normalised so the long weights sum to 1.0 and no single
   stock exceeds 5%. Redistribute any excess proportionally.
7. Hold SPY at weight -1.0 as a hedge, giving gross exposure of 2.0 and net
   exposure near 0.
8. Rebalance monthly to these target weights. The strategy is never out of the
   market.

Implementation notes
* "N sessions ago" counts back from the decision date's close (the last row),
  so "close 21 sessions ago" is prices.iloc[-22] and "close 252 sessions ago"
  is prices.iloc[-253].
* Eligibility: a stock column (SPY excluded) with a price on every one of the
  last 273 sessions. Volatility uses the 252 daily returns ending at the
  decision date (sample std, ddof=1) times sqrt(252); stocks with zero
  volatility are skipped.
* Z-scores use the cross-sectional mean and sample std (ddof=1); a horizon
  with zero dispersion gives z = 0.
* Ties in the average z-score are broken by ticker (alphabetical).
* If fewer than 50 stocks are eligible, all eligible stocks are held. The 5% cap
  is applied by iterative water-filling: capped stocks are fixed at 5% and the
  rest of the 100% is shared among the others in proportion to max(z,0)+1. If
  fewer than 20 stocks are held, every one sits at 5% and the long side sums to
  less than 1 (the cap takes precedence); SPY is still -1.0 as rule 7 says.
* The SPY weight is -1.0, trimmed only by floating-point dust if the long
  weights sum a hair above 1.0, so gross exposure never exceeds 2.0.
* The engine's forced first decision is not a month-end; it is treated the
  same way, using the latest close.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

HEDGE = "SPY"
SKIP = 21
SHORT_H = 147
LONG_H = 252
VOL_WINDOW = 252
MIN_HISTORY = 273
TOP_N = 50
CAP = 0.05
HEDGE_WEIGHT = -1.0


def _zscore(s: pd.Series) -> pd.Series:
    sd = float(s.std(ddof=1)) if len(s) > 1 else 0.0
    if not math.isfinite(sd) or sd <= 0.0:
        return pd.Series(0.0, index=s.index)
    return (s - s.mean()) / sd


def _cap_weights(raw: np.ndarray, cap: float) -> np.ndarray:
    n = len(raw)
    capped = np.zeros(n, dtype=bool)
    w = raw / raw.sum()
    for _ in range(n + 1):
        free = ~capped
        remaining = 1.0 - cap * capped.sum()
        if not free.any() or remaining <= 0.0:
            break
        w = np.where(capped, cap, 0.0)
        w[free] = raw[free] / raw[free].sum() * remaining
        new = free & (w > cap)
        if not new.any():
            break
        capped |= new
    w = np.where(capped, cap, w)
    return w


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MIN_HISTORY:
            return {HEDGE: HEDGE_WEIGHT} if HEDGE in prices.columns else {}
        stocks = prices.drop(columns=[HEDGE], errors="ignore")
        recent = stocks.iloc[-MIN_HISTORY:]
        eligible = recent.columns[recent.notna().all().to_numpy()]
        px = recent[eligible]

        p_skip = px.iloc[-1 - SKIP]
        ret6 = p_skip / px.iloc[-1 - SHORT_H] - 1.0
        ret12 = p_skip / px.iloc[-1 - LONG_H] - 1.0
        daily = px.iloc[-(VOL_WINDOW + 1):].pct_change().iloc[1:]
        vol = daily.std(ddof=1) * math.sqrt(252.0)

        ok = (vol > 0.0) & np.isfinite(vol) & np.isfinite(ret6) & np.isfinite(ret12)
        ret6, ret12, vol = ret6[ok], ret12[ok], vol[ok]

        out: dict[str, float] = {}
        if len(vol) > 0:
            score = (_zscore(ret6 / vol) + _zscore(ret12 / vol)) / 2.0
            table = pd.DataFrame({"ticker": score.index.astype(str), "z": score.to_numpy()})
            table = table.sort_values(["z", "ticker"], ascending=[False, True]).head(TOP_N)
            raw = np.maximum(table["z"].to_numpy(dtype=float), 0.0) + 1.0
            w = _cap_weights(raw, CAP)
            out = {t: float(x) for t, x in zip(table["ticker"], w) if x > 0.0}

        long_gross = sum(out.values())
        if HEDGE in prices.columns:
            out[HEDGE] = -min(-HEDGE_WEIGHT, 2.0 - long_gross)
        return out

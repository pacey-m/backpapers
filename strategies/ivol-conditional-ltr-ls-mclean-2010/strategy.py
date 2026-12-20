"""Long-term reversal within high idiosyncratic risk stocks (long-short).

Paper: McLean, R. D. (2010), "Idiosyncratic Risk, Long-Term Reversal, and
Momentum", Journal of Financial and Quantitative Analysis.
doi:10.1017/s0022109010000311

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each decision date. Decide on the last
   session of each month.
2. Idiosyncratic volatility: take the last 60 daily returns of each stock and of
   an equal-weight average of all current members (the market proxy). Regress
   each stock's returns on the market's with an intercept, and take the standard
   deviation of the residuals.
3. Keep the stocks in the top third (tercile) of idiosyncratic volatility.
4. Long-term past return: the cumulative return from 480 sessions ago to 120
   sessions ago (about months t-24 to t-6). Skip stocks with missing prices over
   this window.
5. Within the high-idiosyncratic-volatility group, rank by past return. Go long
   the bottom 30% (losers) with equal weights summing to +0.5, and short the top
   30% (winners) with equal weights summing to -0.5.
6. Hold until the next month-end, then recompute. Gross exposure is 1.0, with no
   other positions.

Implementation notes
* Daily returns are close-to-close (p_t / p_{t-1} - 1), computed without
  filling gaps. The market proxy on each day is the mean return across all
  current members priced on both days.
* Idiosyncratic volatility is computed only for stocks with all 60 returns.
  The residual standard deviation uses ddof=1 (the choice does not change the
  ranking, since every stock uses the same 60 observations).
* The top tercile is the n // 3 stocks with the highest idiosyncratic
  volatility (ties broken by ticker). Following the rule order, stocks without
  a complete 480-to-120 price window are dropped after the tercile cut.
* "Bottom/top 30%" is int(0.3 * m) stocks of the m remaining (at least one each
  side when m >= 2); ties broken by ticker.
* The price at "480 sessions ago" is row -481 and at "120 sessions ago" row
  -121, so lookback = 481. If the window is shorter, or the group is too small,
  the strategy holds nothing.
* The forced first decision is not a month-end; the same rules are applied there.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

IVOL_WINDOW = 60
LTR_START = 480   # sessions ago
LTR_END = 120     # sessions ago
TAIL_FRACTION = 0.30
SIDE_WEIGHT = 0.5


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = LTR_START + 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < LTR_START + 1:
            return {}

        # Idiosyncratic volatility over the last 60 daily returns.
        rets = (prices / prices.shift(1) - 1.0).iloc[-IVOL_WINDOW:]
        market = rets.mean(axis=1, skipna=True)
        if market.isna().any():
            return {}
        y = rets.loc[:, rets.notna().all(axis=0)]
        if y.shape[1] < 3:
            return {}
        x = market.to_numpy(dtype=float)
        xc = x - x.mean()
        var_x = float((xc ** 2).sum())
        if var_x <= 0.0:
            return {}
        ym = y.to_numpy(dtype=float)
        yc = ym - ym.mean(axis=0)
        beta = (xc[:, None] * yc).sum(axis=0) / var_x
        resid = yc - beta[None, :] * xc[:, None]
        ivol = pd.Series(resid.std(axis=0, ddof=1), index=y.columns)

        # Top tercile of idiosyncratic volatility (ties by ticker).
        order = sorted(ivol.index, key=lambda t: (-float(ivol[t]), str(t)))
        high = order[: len(order) // 3]

        # Long-term past return from t-480 to t-120, complete windows only.
        window = prices.iloc[-(LTR_START + 1):-LTR_END]
        p0 = prices.iloc[-(LTR_START + 1)]
        p1 = prices.iloc[-(LTR_END + 1)]
        past: dict[str, float] = {}
        for t in high:
            if window[t].isna().any():
                continue
            a, b = float(p0[t]), float(p1[t])
            if not (np.isfinite(a) and np.isfinite(b)) or a <= 0.0:
                continue
            past[t] = b / a - 1.0

        m = len(past)
        k = int(TAIL_FRACTION * m)
        if m >= 2:
            k = max(k, 1)
        if k == 0 or 2 * k > m:
            return {}

        ranked = sorted(past, key=lambda t: (past[t], str(t)))
        losers = ranked[:k]
        winners = ranked[-k:]
        out: dict[str, float] = {}
        for t in losers:
            out[t] = SIDE_WEIGHT / k
        for t in winners:
            out[t] = -SIDE_WEIGHT / k
        return out

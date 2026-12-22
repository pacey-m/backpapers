"""Price-only mispricing composite long-short (S&P 500).

Paper: Stambaugh, R. F. and Yuan, Y. (2017), "Mispricing Factors",
Review of Financial Studies 30(4), 1270-1315. doi:10.1093/rfs/hhw107

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date, using the adjusted daily
   closes provided.
2. At each month-end, compute for every stock with enough history:
   (a) momentum = return from 252 sessions ago to 21 sessions ago (12-1 months);
   (b) idiosyncratic volatility = standard deviation of the residuals of daily
   stock returns regressed on the equal-weighted average return of all current
   members, over the last 126 sessions.
3. Rank stocks cross-sectionally on each signal: for momentum, a higher return
   gets a better rank (less overpriced); for idiosyncratic volatility, a lower
   value gets a better rank. Rank scores run from 0 (worst) to 1 (best).
4. Composite score = simple average of the two rank scores. Drop stocks missing
   either signal.
5. Go long the top 10% of stocks by composite score at equal weight, totalling
   +1.0 of NAV. Go short the bottom 10% at equal weight, totalling -1.0 of NAV
   (gross exposure 2).
6. Rebalance at every month-end to the new target weights. Trades execute at
   the next session's close.

Implementation notes
* Daily simple returns (close / previous close - 1).
* "Enough history": a stock qualifies only if it has a positive price on every
  one of the last 253 sessions (252 returns), so both signal windows are free
  of NaNs. Others are skipped.
* Momentum = close 21 sessions ago (iloc[-22]) / close 252 sessions ago
  (iloc[-253]) - 1.
* Market proxy = cross-sectional mean of the daily returns of all current
  members (NaNs skipped) over the last 126 sessions. Idiosyncratic volatility =
  sample standard deviation (ddof=1) of the residuals of an OLS of the stock's
  return on that proxy, with intercept.
* Rank scores use average ranks for ties, scaled to (rank - 1) / (n - 1).
* Tail size = floor(10% of qualifying stocks), at least 1. Ties in the
  composite score are broken by ticker (alphabetical) for determinism.
* If fewer than 50 stocks qualify, or the market proxy is degenerate, return
  None (no change).
* Leg weights are multiplied by (1 - 1e-12) purely as a floating-point guard so
  the gross never exceeds 2.0 through rounding.
* The forced first decision is not a month-end; it is treated like one.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOM_LONG = 252      # sessions ago, start of momentum window
MOM_SKIP = 21       # sessions ago, end of momentum window
IVOL_WINDOW = 126   # sessions of daily returns for the regression
TAIL = 0.10
MIN_STOCKS = 50
LEG = 1.0
FP_GUARD = 1.0 - 1e-12


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if len(prices) < MOM_LONG + 1:
            return None
        window = prices.iloc[-(MOM_LONG + 1):]
        ok = window.notna().all() & (window > 0).all()
        valid = [c for c in window.columns if bool(ok[c])]
        if len(valid) < MIN_STOCKS:
            return None
        px = window[valid]

        # (a) momentum, 12-1 months
        mom = px.iloc[-(MOM_SKIP + 1)] / px.iloc[-(MOM_LONG + 1)] - 1.0

        # (b) idiosyncratic volatility vs equal-weighted market of all members
        recent = prices.iloc[-(IVOL_WINDOW + 1):]
        rets = (recent / recent.shift(1) - 1.0).iloc[1:]
        rets = rets.replace([np.inf, -np.inf], np.nan)
        market = rets.mean(axis=1, skipna=True)
        if market.isna().any():
            return None
        m_c = market - market.mean()
        m_var = float((m_c ** 2).sum())
        if not np.isfinite(m_var) or m_var <= 0.0:
            return None
        rs = rets[valid]
        rs_c = rs - rs.mean()
        beta = rs_c.mul(m_c, axis=0).sum() / m_var
        resid = rs_c.to_numpy() - np.outer(m_c.to_numpy(), beta.to_numpy())
        ivol = pd.Series(resid.std(axis=0, ddof=1), index=valid)

        sig = pd.DataFrame({"mom": mom, "ivol": ivol})
        sig = sig.replace([np.inf, -np.inf], np.nan).dropna()
        n = len(sig)
        if n < MIN_STOCKS:
            return None

        mom_score = (sig["mom"].rank(method="average", ascending=True) - 1.0) / (n - 1)
        ivol_score = (sig["ivol"].rank(method="average", ascending=False) - 1.0) / (n - 1)
        composite = (mom_score + ivol_score) / 2.0

        k = max(int(np.floor(TAIL * n)), 1)
        table = pd.DataFrame({"score": composite, "ticker": composite.index})
        longs = table.sort_values(["score", "ticker"], ascending=[False, True])["ticker"].iloc[:k]
        shorts = table.sort_values(["score", "ticker"], ascending=[True, True])["ticker"].iloc[:k]

        w = LEG / k * FP_GUARD
        out: dict[str, float] = {str(t): float(w) for t in longs}
        for t in shorts:
            out[str(t)] = float(-w)
        return out

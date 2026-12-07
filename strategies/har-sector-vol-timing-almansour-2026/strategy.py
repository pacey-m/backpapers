"""HAR volatility timing of sector portfolios.

Paper: Almansour, B. Y., Shojaei, S. A., Armosh, F. and Boateng, B. O. (2026),
"Climate Transition and Digital Asset Information in Forecasting European Sector
Volatility: Signal Versus Noise", Risks. doi:10.3390/risks14110264

Rules (meta.json "rules"):
1. Universe: the nine sector ETFs XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV and XLY
   are traded. SPY and ^VIX are used only as predictors and always have weight 0.
2. Rebalance on the last session of each week.
3. Build weekly blocks. Starting from the current rebalance date and going
   backwards, split the available history into consecutive non-overlapping
   blocks of 5 sessions. The most recent block ends on the current date.
4. Weekly realised variance: for each sector ETF and for SPY, RV_w is the sum of
   squared daily log returns within a block.
5. Regressors, all known at the end of week t. (a) Weekly component: log RV_w(t)
   of the sector. (b) Monthly component: log of the mean RV_w over weeks t-3 to t.
   (c) Quarterly component: log of the mean RV_w over weeks t-12 to t.
   (d) Market component: log RV_w(t) of SPY. (e) VIX component: log of
   ((^VIX close at the end of week t / 100)^2 / 52).
6. Target: log RV_w(t+1) of the sector, i.e. next week's log realised variance.
7. Estimation: for each sector, fit the regression by OLS with an intercept on the
   most recent 104 weekly observations whose target week is complete. Record the
   residual variance s2.
8. Forecast: apply the fitted coefficients to the regressors of the current week.
   Forecast variance = exp(fitted log value + 0.5*s2). Forecast volatility
   sigma_f is the square root of the forecast variance.
9. Target volatility for each sector, sigma_t: the square root of the mean RV_w
   over the same 104 estimation weeks.
10. Weight of each sector = (1/9) * min(sigma_t / sigma_f, 2). Uninvested capital
    is cash that earns nothing.
11. If a sector lacks enough history for 104 estimation weeks plus 13 lag weeks,
    or the regression fails, give it weight 1/9 (unscaled).

Implementation notes
* Daily log returns ln(P_t / P_{t-1}). Blocks of 5 returns are cut backwards from
  the decision date; the incomplete oldest block is dropped. A block with a
  missing return has no RV (NaN).
* Blocks are indexed 0..B-1, with B-1 the current week. Estimation rows are the
  weeks t = B-105 .. B-2 (targets t+1 = B-104 .. B-1, all complete), so 117
  blocks (585 returns, 586 prices) are needed; lookback = 600 sessions.
* "The same 104 estimation weeks" for sigma_t is read as the regressor weeks t
  of the 104 estimation observations (B-105 .. B-2).
* RV is floored at 1e-10 before every log. ^VIX is forward-filled and read at
  each block's last session.
* s2 = sum of squared residuals / (n - 6). OLS via numpy.linalg.lstsq. Any
  non-finite input, failed solve or non-positive forecast gives the 1/9 fallback.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
MARKET = "SPY"
VIX = "^VIX"
BLOCK = 5
MONTH_WEEKS = 4
QUARTER_WEEKS = 13
EST_WEEKS = 104
N_PARAMS = 6
SLICE = 1.0 / 9.0
MAX_SCALE = 2.0
RV_FLOOR = 1e-10


class Strategy(BaseStrategy):
    universe = SECTORS + [MARKET, VIX]
    rebalance = "W"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        out = {t: SLICE for t in SECTORS}
        out[MARKET] = 0.0
        out[VIX] = 0.0

        rets = np.log(prices[SECTORS + [MARKET]]).diff().iloc[1:]
        n_blocks = len(rets) // BLOCK
        needed = EST_WEEKS + QUARTER_WEEKS  # 117 blocks
        if n_blocks < needed:
            return out
        rets = rets.iloc[len(rets) - n_blocks * BLOCK:]
        group = np.repeat(np.arange(n_blocks), BLOCK)
        rv = (rets ** 2).groupby(group).sum(min_count=BLOCK)

        vix = prices[VIX].ffill()
        block_ends = rets.index[BLOCK - 1::BLOCK]
        vix_end = vix.loc[block_ends].to_numpy(dtype=float)
        vix_comp = np.log(np.maximum((vix_end / 100.0) ** 2 / 52.0, RV_FLOOR))
        mkt_comp = np.log(np.maximum(rv[MARKET].to_numpy(dtype=float), RV_FLOOR))

        cur = n_blocks - 1
        idx = np.arange(cur - EST_WEEKS, cur)  # regressor weeks; targets idx + 1

        for s in SECTORS:
            rv_s = rv[s]
            raw = rv_s.to_numpy(dtype=float)
            weekly = np.log(np.maximum(raw, RV_FLOOR))
            monthly = np.log(np.maximum(rv_s.rolling(MONTH_WEEKS).mean().to_numpy(dtype=float), RV_FLOOR))
            quarterly = np.log(np.maximum(rv_s.rolling(QUARTER_WEEKS).mean().to_numpy(dtype=float), RV_FLOOR))

            design = np.column_stack(
                [np.ones(n_blocks), weekly, monthly, quarterly, mkt_comp, vix_comp]
            )
            x = design[idx]
            y = weekly[idx + 1]
            x_cur = design[cur]
            if not (np.isfinite(x).all() and np.isfinite(y).all() and np.isfinite(x_cur).all()):
                continue
            try:
                beta = np.linalg.lstsq(x, y, rcond=None)[0]
            except np.linalg.LinAlgError:
                continue
            resid = y - x @ beta
            s2 = float(resid @ resid) / (len(y) - N_PARAMS)
            var_f = float(np.exp(float(x_cur @ beta) + 0.5 * s2))
            sigma_f = float(np.sqrt(var_f)) if np.isfinite(var_f) else float("nan")
            sigma_t = float(np.sqrt(np.mean(raw[idx])))
            if not (np.isfinite(sigma_f) and sigma_f > 0.0 and np.isfinite(sigma_t)):
                continue
            out[s] = float(SLICE * min(sigma_t / sigma_f, MAX_SCALE))
        return out

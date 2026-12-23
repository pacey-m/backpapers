"""Investor boycott beta long-short on S&P 500 stocks.

Paper: Luo, H. and Balvers, R. J. (2017), "Social Screens and Systematic
Investor Boycott Risk", Journal of Financial and Quantitative Analysis 52(1),
365-399. doi:10.1017/s0022109016000910

Rules (meta.json "rules"):
1. Boycott factor proxy: each day, take the equal-weighted average daily return
   of MO, PM, STZ, TAP and BF-B (use the tickers that have a price on that
   date). Subtract beta times the SPY daily return. Beta is estimated by OLS
   over the same 500-session window, so the factor is uncorrelated with SPY.
2. At each month-end decision date, take the last 500 sessions of daily returns
   (use at least 250 if fewer are available). Drop S&P 500 members with missing
   data in the window.
3. Exclude the five sin tickers from the ranking, so only non-sin stocks are
   sorted.
4. For each remaining member, regress its daily returns on SPY returns and the
   boycott factor with OLS. Its boycott beta is the coefficient on the factor.
5. Rank stocks by boycott beta. Go long the top quintile at equal weights
   totalling +0.5, and short the bottom quintile at equal weights totalling
   -0.5. The weights sum to zero and gross exposure is 1.0, and no weight is
   put on SPY or the sin tickers.
6. Rebalance monthly to the new weights. Positions can be held across months.

Implementation notes
* Universe: "SP500" plus only the extra tickers that are outside the index's
  ticker list: SPY and BF-B. MO, PM, STZ and TAP are S&P 500 members, so the
  engine already supplies their columns through "SP500"; listing them again is
  rejected by data_coverage. meta.instruments must therefore read
  ["SP500", "SPY", "BF-B"] to match this universe. The factor still uses all
  five sin tickers, read from the columns of ``prices`` (rule 1: the tickers
  that have a price on that date).
* The index may carry Brown-Forman B as "BF.B"; it is the same security as
  BF-B. BF-B is used for the basket; if only "BF.B" is present, it stands in.
  Either name is excluded from the ranking (rule 3). If a ticker appears twice
  in ``prices``, the first column is used.
* lookback = 500 rows (the most an index universe allows), which gives 499
  daily returns rather than 500; the difference is negligible.
* Returns are close-to-close, prices / previous price - 1, with no filling.
* The sin basket's daily return is the mean over the sin tickers priced that
  day. If fewer than 3 sin tickers have at least 250 returns in the window, the
  strategy returns None (no change), as do degenerate windows (too few common
  days or zero SPY variance).
* The factor beta is the OLS slope (with intercept) of the sin basket on SPY;
  factor = basket - beta * SPY, so it has zero sample covariance with SPY.
* Each stock is regressed on [1, SPY, factor] with np.linalg.lstsq over the
  days where the stock, SPY and the factor all have a return. A stock with
  fewer than 250 such observations is dropped. This is the simplest reading of
  "drop members with missing data / use at least 250 if fewer are available":
  recent listings with at least 250 sessions of returns are kept.
* SPY and the sin tickers are never ranked and never receive a weight.
* Quintile size is floor(N / 5). Ties are broken by ticker name. With fewer
  than 5 rankable stocks the portfolio is flat.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

SIN_TICKERS = ["MO", "PM", "STZ", "TAP", "BF-B"]
SIN_ALIASES = {"BF-B": "BF.B"}
MARKET = "SPY"
MIN_OBS = 250
MIN_SIN = 3
LEG_WEIGHT = 0.5
QUANTILES = 5


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY", "BF-B"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        px = prices.loc[:, ~prices.columns.duplicated()]
        if MARKET not in px.columns:
            return None
        rets = (px / px.shift(1) - 1.0).iloc[1:]
        rets = rets.replace([np.inf, -np.inf], np.nan)
        spy = rets[MARKET]

        # 1. Boycott factor: sin basket minus its SPY beta times SPY.
        sin_cols = []
        for t in SIN_TICKERS:
            col = t
            if col not in rets.columns or int(rets[col].notna().sum()) < MIN_OBS:
                alias = SIN_ALIASES.get(t)
                if alias is not None and alias in rets.columns:
                    col = alias
            if col in rets.columns and int(rets[col].notna().sum()) >= MIN_OBS:
                sin_cols.append(col)
        if len(sin_cols) < MIN_SIN:
            return None
        sin = rets[sin_cols].mean(axis=1, skipna=True)
        both = sin.notna() & spy.notna()
        if int(both.sum()) < MIN_OBS:
            return None
        x = spy[both]
        y = sin[both]
        xc = x - x.mean()
        var = float((xc ** 2).sum())
        if var <= 0.0:
            return None
        beta = float((xc * (y - y.mean())).sum()) / var
        factor = sin - beta * spy

        # 2-4. Regress each non-sin member on [1, SPY, factor].
        base_ok = spy.notna() & factor.notna()
        n_rows = int(base_ok.sum())
        if n_rows < MIN_OBS:
            return None
        excluded = set(SIN_TICKERS) | set(SIN_ALIASES.values()) | {MARKET}
        stocks = [c for c in rets.columns if c not in excluded]
        R = rets.loc[base_ok, stocks]
        X = np.column_stack([
            np.ones(n_rows),
            spy[base_ok].to_numpy(dtype=float),
            factor[base_ok].to_numpy(dtype=float),
        ])

        counts = R.notna().sum()
        betas: dict[str, float] = {}
        full = [c for c in stocks if int(counts[c]) == n_rows]
        if full:
            coef, _, _, _ = np.linalg.lstsq(X, R[full].to_numpy(dtype=float), rcond=None)
            for c, b in zip(full, coef[2]):
                betas[c] = float(b)
        partial = [c for c in stocks if MIN_OBS <= int(counts[c]) < n_rows]
        for c in partial:
            mask = R[c].notna().to_numpy()
            coef, _, _, _ = np.linalg.lstsq(X[mask], R[c].to_numpy(dtype=float)[mask], rcond=None)
            betas[c] = float(coef[2])

        # 5. Quintile long-short on boycott beta.
        table = pd.DataFrame({"beta": pd.Series(betas, dtype=float)})
        table = table[np.isfinite(table["beta"])]
        table["ticker"] = table.index
        q = len(table) // QUANTILES
        if q == 0:
            return {}
        longs = table.sort_values(["beta", "ticker"], ascending=[False, True]).head(q)
        shorts = table.sort_values(["beta", "ticker"], ascending=[True, True]).head(q)

        out: dict[str, float] = {}
        for t in longs["ticker"]:
            out[str(t)] = LEG_WEIGHT / q
        for t in shorts["ticker"]:
            out[str(t)] = -LEG_WEIGHT / q
        return out

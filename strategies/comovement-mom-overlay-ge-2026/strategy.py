"""Volatility-scaled momentum with a style co-movement overlay.

Paper: Ge, Z. (2026), "Co-Movement and Momentum Crashes: Three Pre-Registered
Discovery-Confirmation Tests across 24 Equity Markets", SSRN working paper.
doi:10.2139/ssrn.7739258

Rules (meta.json "rules"):
1. Decide on the last session of each month; trades fill at the next session's
   close.
2. Momentum signal: for each S&P 500 member on the decision date, compute the
   return from the close 252 sessions ago to the close 21 sessions ago (12-1
   month momentum). Skip stocks without a full 252-session price history.
3. Raw portfolio: go long the top decile of stocks by this return in equal
   weights summing to +0.5. Go short the bottom decile in equal weights summing
   to -0.5.
4. Volatility scaling: hold the raw weights fixed and compute the portfolio's
   daily returns over the last 126 sessions. Annualise their standard deviation
   with sqrt(252). The volatility scale is 0.12 divided by this volatility.
5. Co-movement measure: from daily returns of IWD, IWF, IWN, IWO, IJJ and IJK
   over the last 63 sessions, compute the 6x6 correlation matrix and average its
   15 off-diagonal pairwise correlations. Compute this measure on the current
   month-end and on each of the previous 12 month-ends, each with its own
   63-session window ending on that date.
6. Standardise: z = (current measure - mean of the previous 12 month-end
   measures) / standard deviation of those 12 measures. If the standard
   deviation is zero, set z = 0.
7. Overlay factor = clip(1 - 0.25 * z, 0.5, 1.5).
8. Final weights = raw weights x volatility scale x overlay factor. If the sum
   of absolute weights exceeds 2, scale all weights down proportionally so that
   it equals 2.
9. The style ETFs always have weight 0. Capital not used by the long-short book
   stays in cash, which earns nothing.

Implementation notes
* The decision date's close is the last row. "252 sessions ago" is row -253 and
  "21 sessions ago" is row -22. "Full 252-session history" is read as: no NaN
  price in the last 253 rows. If the window has fewer than 253 rows, all
  weights are zero.
* Decile size n = max(1, floor(N / 10)) for N eligible stocks. Ties are broken
  by ticker (alphabetical) for determinism. If N < 2 nothing is held.
* Volatility: daily simple returns of the selected stocks over the last 126
  sessions, missing returns filled with 0, weighted with the fixed raw weights;
  sample standard deviation (ddof=1). A zero or NaN volatility gives scale 1.
* Previous month-ends are the last session of each earlier calendar month in
  the window (the current month's last row is the current measure, which also
  covers the engine's forced non-month-end first decision). Up to the 12 most
  recent are used, each only if its 63-return window fits in the window; a
  measure that is NaN is skipped. With fewer than 6 past measures, z = 0.
  The standard deviation of the past measures is the sample one (ddof=1);
  zero or NaN gives z = 0.
* lookback = 400 sessions covers 12 prior month-ends plus their 63-session
  windows.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

STYLE = ["IWD", "IWF", "IWN", "IWO", "IJJ", "IJK"]
MOM_LONG = 252
MOM_SKIP = 21
LEG_GROSS = 0.5
VOL_WINDOW = 126
VOL_TARGET = 0.12
CORR_WINDOW = 63
Z_MONTHS = 12
MIN_PAST = 6
OVERLAY_SLOPE = 0.25
OVERLAY_MIN = 0.5
OVERLAY_MAX = 1.5
MAX_GROSS = 2.0


def _avg_corr(rets: pd.DataFrame) -> float:
    corr = rets.corr().to_numpy()
    iu = np.triu_indices(corr.shape[0], k=1)
    return float(np.mean(corr[iu]))


class Strategy(BaseStrategy):
    universe = ["SP500", "IWD", "IWF", "IWN", "IWO", "IJJ", "IJK"]
    rebalance = "M"
    lookback = 400

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if len(prices) < MOM_LONG + 1:
            return {}
        stocks = prices[[c for c in prices.columns if c not in STYLE]]

        # Momentum on stocks with a full price history.
        window = stocks.iloc[-(MOM_LONG + 1):]
        eligible = window.columns[window.notna().all()]
        if len(eligible) < 2:
            return {}
        mom = window[eligible].iloc[-(MOM_SKIP + 1)] / window[eligible].iloc[0] - 1.0
        table = pd.DataFrame({"ticker": list(eligible), "mom": mom.to_numpy()})
        n = max(1, len(eligible) // 10)
        longs = table.sort_values(["mom", "ticker"], ascending=[False, True])["ticker"].iloc[:n]
        shorts = table.sort_values(["mom", "ticker"], ascending=[True, True])["ticker"].iloc[:n]
        raw = pd.Series(0.0, index=pd.Index(sorted(set(longs) | set(shorts))))
        raw = raw.add(pd.Series(LEG_GROSS / n, index=list(longs)), fill_value=0.0)
        raw = raw.add(pd.Series(-LEG_GROSS / n, index=list(shorts)), fill_value=0.0)

        # Volatility scale from the fixed raw portfolio's past daily returns.
        rets = stocks[list(raw.index)].iloc[-(VOL_WINDOW + 1):].pct_change(fill_method=None).iloc[1:]
        port = rets.fillna(0.0).to_numpy() @ raw.to_numpy()
        vol = float(pd.Series(port).std()) * math.sqrt(252.0)
        scale = VOL_TARGET / vol if (math.isfinite(vol) and vol > 0.0) else 1.0

        # Co-movement z-score of the style ETFs.
        style_rets = prices[STYLE].pct_change(fill_method=None)
        current = _avg_corr(style_rets.iloc[-CORR_WINDOW:])
        pos = pd.Series(np.arange(len(prices)), index=prices.index)
        month_last = pos.groupby(prices.index.to_period("M")).last().iloc[:-1]
        past = []
        for p in month_last.iloc[-Z_MONTHS:].tolist():
            if p >= CORR_WINDOW:
                m = _avg_corr(style_rets.iloc[p - CORR_WINDOW + 1:p + 1])
                if math.isfinite(m):
                    past.append(m)
        z = 0.0
        if len(past) >= MIN_PAST and math.isfinite(current):
            sd = float(np.std(past, ddof=1))
            if math.isfinite(sd) and sd > 0.0:
                z = (current - float(np.mean(past))) / sd
        overlay = min(max(1.0 - OVERLAY_SLOPE * z, OVERLAY_MIN), OVERLAY_MAX)

        final = raw * scale * overlay
        gross = float(final.abs().sum())
        if gross > MAX_GROSS:
            final = final * (MAX_GROSS / gross)
        out = {t: float(w) for t, w in final.items()}
        for t in STYLE:
            if t in prices.columns:
                out[t] = 0.0
        return out

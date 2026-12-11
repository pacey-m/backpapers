"""Country ETF momentum scaled down by the absorption ratio.

Paper: Ge, Z. (2026), "Co-Movement and Momentum Crashes: Three Pre-Registered
Discovery-Confirmation Tests across 24 Equity Markets", SSRN working paper.
doi:10.2139/ssrn.7739258

Rules (meta.json "rules"):
1. Universe: the 22 country ETFs listed in instruments. Decisions are taken at
   the last session of each month, and positions are held for one month.
2. Momentum signal: for each ETF, take the 12-1 month return. This is the
   month-end close 1 month ago divided by the month-end close 12 months ago,
   minus 1, using adjusted closes on the last session of each calendar month.
3. Rank the ETFs by this return. The top third (the 7 highest) form the long leg
   and the bottom third (the 7 lowest) form the short leg. Base weights are +1/7
   for each long ETF and -1/7 for each short ETF, so the long leg is +100% and
   the short leg -100% of NAV.
4. Absorption ratio (AR): on a given date, take the daily simple returns of all
   22 ETFs over the last 252 sessions. Compute their sample covariance matrix
   and its eigenvalues. AR is the largest eigenvalue divided by the sum of all
   eigenvalues.
5. Compute AR on the current month-end and on each of the previous 12
   month-ends (13 values, each from its own trailing 252-session window).
   Standardise the current value: z = (AR_now - mean of the 13 values) /
   standard deviation of the 13 values. If the standard deviation is 0, set z = 0.
6. Overlay scale: s = 1 if z <= 0; s = 1 - 0.5*z if 0 < z < 2; s = 0 if z >= 2.
   Final weights are the base weights multiplied by s.
7. Exposure removed by the scaling stays in cash, which earns nothing. Maximum
   gross exposure is 200% (when s = 1).

Implementation notes
* Month-end closes are the last close of each calendar month in the window. The
  decision date's close (last row) is the "current month-end"; on the engine's
  forced first decision (not a month-end) the latest close stands in for it.
  The 1-month-ago close is month_end.iloc[-2], the 12-months-ago close
  month_end.iloc[-13].
* AR windows: 252 daily returns ending at each month-end session (253 prices).
  Rows with any missing return are dropped before the covariance (ddof=1).
  Eigenvalues via numpy.linalg.eigvalsh.
* Standardisation uses the sample standard deviation (ddof=1). If fewer than 6
  AR values are available, z = 0. A non-finite or zero standard deviation gives
  z = 0.
* Momentum ties are broken by the ticker order of ``universe``. If fewer than 14
  ETFs have a valid momentum value, the portfolio is flat.
* lookback = 600 sessions covers 13 month-ends of AR windows (about 12*21 + 253
  rows) with margin.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

LEG_SIZE = 7
AR_WINDOW = 252
AR_PRIOR_MONTHS = 12
MIN_AR_VALUES = 6
SCALE_SLOPE = 0.5
Z_CUTOFF = 2.0


def _absorption_ratio(rets: pd.DataFrame) -> float:
    clean = rets.dropna(how="any")
    if len(clean) < 2:
        return float("nan")
    cov = np.cov(clean.to_numpy(dtype=float), rowvar=False, ddof=1)
    eig = np.linalg.eigvalsh(cov)
    total = float(eig.sum())
    if not np.isfinite(total) or total <= 0.0:
        return float("nan")
    return float(eig.max()) / total


class Strategy(BaseStrategy):
    universe = [
        "SPY", "EWA", "EWC", "EWG", "EWH", "EWJ", "EWU", "EWS", "EWL", "EWP", "EWQ",
        "EWI", "EWN", "EWD", "EWK", "EWO", "EWZ", "EWW", "EWY", "EWT", "EZA", "EWM",
    ]
    rebalance = "M"
    lookback = 600

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}
        px = prices[self.universe]

        # Momentum (12-1) from month-end closes.
        month_end = px.groupby(px.index.to_period("M")).last()
        if len(month_end) < 13:
            return flat
        mom = month_end.iloc[-2] / month_end.iloc[-13] - 1.0
        valid = [t for t in self.universe if np.isfinite(mom[t])]
        if len(valid) < 2 * LEG_SIZE:
            return flat
        order = sorted(valid, key=lambda t: (-float(mom[t]), self.universe.index(t)))
        longs = order[:LEG_SIZE]
        shorts = order[-LEG_SIZE:]

        # Absorption ratio at the current and previous 12 month-ends.
        rets = px.pct_change()
        last_dates = pd.Series(px.index, index=px.index).groupby(px.index.to_period("M")).last()
        prior_dates = list(last_dates.iloc[:-1].iloc[-AR_PRIOR_MONTHS:])
        positions = [int(p) for p in px.index.get_indexer(prior_dates)] + [len(px) - 1]
        ar_values = []
        for pos in positions:
            if pos < AR_WINDOW:
                continue
            ar = _absorption_ratio(rets.iloc[pos - AR_WINDOW + 1: pos + 1])
            if np.isfinite(ar):
                ar_values.append(ar)

        z = 0.0
        current_ok = len(px) - 1 >= AR_WINDOW and len(ar_values) >= MIN_AR_VALUES
        if current_ok:
            vals = np.array(ar_values, dtype=float)
            sd = float(np.std(vals, ddof=1))
            if np.isfinite(sd) and sd > 0.0:
                z = (float(vals[-1]) - float(vals.mean())) / sd

        if z <= 0.0:
            scale = 1.0
        elif z < Z_CUTOFF:
            scale = 1.0 - SCALE_SLOPE * z
        else:
            scale = 0.0
        if scale <= 0.0:
            return flat

        w = 1.0 / LEG_SIZE * scale
        out = dict(flat)
        for t in longs:
            out[t] = float(w)
        for t in shorts:
            out[t] = float(-w)
        return out

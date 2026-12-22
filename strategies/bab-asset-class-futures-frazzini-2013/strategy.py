"""Betting Against Beta across asset-class futures.

Paper: Frazzini, A. and Pedersen, L. H. (2013), "Betting against beta",
Journal of Financial Economics 111(1), 1-25. doi:10.1016/j.jfineco.2013.10.005

Rules (meta.json "rules"):
1. Universe: the 22 listed futures. Use daily returns computed from the
   back-adjusted price series.
2. At each month-end, compute each future's daily return over the past 252
   sessions (require at least 180 valid observations; drop instruments lacking
   them).
3. Market proxy: the inverse-volatility-weighted average of daily returns of all
   instruments, where each instrument's weight is 1/its own 252-day volatility,
   normalised to sum to 1 (weights fixed over the window).
4. Per-instrument volatility sigma_i = std of daily returns over 252 sessions;
   correlation rho_i with the market proxy computed from 3-day overlapping
   returns over the past 252 sessions (daily if too few);
   beta_i_ts = rho_i * sigma_i / sigma_m.
5. Shrunk beta: beta_i = 0.6 * beta_i_ts + 0.4 * 1.
6. Rank instruments by beta_i. Low-beta set = those below the median, high-beta
   set = those above the median (if odd count, the median instrument is excluded).
7. Rank-weighting: z_i = rank of beta_i (1 = lowest). zbar = mean rank. For the
   low set, w_L_i = max(zbar - z_i, 0), for the high set w_H_i = max(z_i - zbar, 0);
   each normalised to sum to 1.
8. Beta of low leg: beta_L = sum(w_L_i * beta_i); beta of high leg:
   beta_H = sum(w_H_i * beta_i).
9. Target weights: w_i = w_L_i / beta_L for low, w_i = -w_H_i / beta_H for high.
   This makes the portfolio ex-ante beta-neutral.
10. If the sum of absolute weights exceeds 2, scale all weights proportionally
    so it equals 2.
11. Hold until the next month-end rebalance; no stops.

Implementation notes
* Daily returns are pct_change of the back-adjusted settlement prices (returns
  only, never price levels). The window is the last 253 rows (252 returns).
* Instruments with fewer than 180 valid returns, or zero volatility, are dropped.
* Market proxy: on each day, the weighted average of the available instruments'
  returns with the fixed inverse-vol weights (renormalised over the instruments
  with a return that day; with complete data this is the plain weighted sum).
* 3-day overlapping returns are rolling 3-day sums of daily returns, for both
  the instrument and the market proxy. "Too few" is read as fewer than 180
  paired 3-day observations; then daily returns are used for the correlation.
  sigma_i and sigma_m are always daily standard deviations.
* Ranks use ascending beta with ties broken by universe order (rank "first").
* Per the extraction notes: if fewer than 8 instruments are valid, return None
  (keep previous positions). As a guard (not in the rules), the same is done if
  sigma_m is not positive or either leg's beta is not positive, since 1/beta
  scaling is then undefined.
* Weights are notional exposure; positions need no cash. Contracts are large.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
MIN_OBS = 180
OVERLAP = 3
SHRINK = 0.6
PRIOR_BETA = 1.0
MIN_INSTRUMENTS = 8
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "RTY=F", "YM=F",
        "ZT=F", "ZF=F", "ZN=F", "ZB=F",
        "CL=F", "NG=F",
        "GC=F", "SI=F", "HG=F",
        "ZC=F", "ZS=F", "ZW=F",
        "6E=F", "6J=F", "6B=F", "6A=F", "6C=F", "6S=F",
    ]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        cols = [t for t in self.universe if t in prices.columns]
        rets = prices[cols].iloc[-(WINDOW + 1):].pct_change().iloc[1:]

        # Rule 2: require enough valid observations; rule 4: volatility.
        counts = rets.count()
        sigma = rets.std()
        valid = [t for t in cols
                 if counts[t] >= MIN_OBS and math.isfinite(float(sigma[t])) and float(sigma[t]) > 0.0]
        if len(valid) < MIN_INSTRUMENTS:
            return None
        rets = rets[valid]
        sigma = sigma[valid]

        # Rule 3: inverse-vol weighted market proxy (fixed weights).
        inv = 1.0 / sigma
        mw = inv / inv.sum()
        num = rets.mul(mw, axis=1).sum(axis=1, min_count=1)
        den = rets.notna().astype(float).mul(mw, axis=1).sum(axis=1)
        mkt = (num / den.where(den > 0.0)).astype(float)
        sigma_m = float(mkt.std())
        if not math.isfinite(sigma_m) or sigma_m <= 0.0:
            return None

        # Rule 4: correlation from 3-day overlapping returns (daily if too few).
        r3 = rets.rolling(OVERLAP).sum()
        m3 = mkt.rolling(OVERLAP).sum()
        betas: dict[str, float] = {}
        for t in valid:
            pair3 = pd.concat([r3[t], m3], axis=1).dropna()
            if len(pair3) >= MIN_OBS:
                rho = float(pair3.iloc[:, 0].corr(pair3.iloc[:, 1]))
            else:
                pair1 = pd.concat([rets[t], mkt], axis=1).dropna()
                rho = float(pair1.iloc[:, 0].corr(pair1.iloc[:, 1]))
            if not math.isfinite(rho):
                continue
            beta_ts = rho * float(sigma[t]) / sigma_m
            betas[t] = SHRINK * beta_ts + (1.0 - SHRINK) * PRIOR_BETA  # rule 5
        if len(betas) < MIN_INSTRUMENTS:
            return None

        # Rules 6-7: rank weights, ties broken by universe order.
        beta = pd.Series(betas, dtype=float)
        z = beta.rank(method="first")
        zbar = float(z.mean())
        low_raw = (zbar - z).clip(lower=0.0)
        high_raw = (z - zbar).clip(lower=0.0)
        if low_raw.sum() <= 0.0 or high_raw.sum() <= 0.0:
            return None
        w_low = low_raw / low_raw.sum()
        w_high = high_raw / high_raw.sum()

        # Rule 8: leg betas.
        beta_l = float((w_low * beta).sum())
        beta_h = float((w_high * beta).sum())
        if beta_l <= 0.0 or beta_h <= 0.0:
            return None

        # Rule 9: beta-neutral target weights.
        target = w_low / beta_l - w_high / beta_h

        # Rule 10: gross cap.
        gross = float(target.abs().sum())
        if gross > MAX_GROSS:
            target = target * (MAX_GROSS / gross)

        out = {t: 0.0 for t in self.universe}
        for t, w in target.items():
            wf = float(w)
            out[str(t)] = wf if math.isfinite(wf) else 0.0
        return out

"""Betting Against Beta: rank-weighted, beta-neutral S&P 500 stocks.

Paper: Frazzini, A. and Pedersen, L. H. (2013), "Betting against beta",
Journal of Financial Economics 111(1), 1-25. doi:10.1016/j.jfineco.2013.10.005

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each month-end decision date, using the
   adjusted closes provided. SPY is the market proxy and is never traded
   (weight 0).
2. At each month-end, compute daily simple returns over the last 250 sessions
   for each stock and for SPY. Drop stocks with missing data in the window.
3. Raw beta = correlation(stock, SPY) * stdev(stock) / stdev(SPY).
   Shrunk beta = 0.6*raw beta + 0.4*1.0.
4. Rank the stocks by shrunk beta. Let z_i = rank_i, with the lowest beta
   ranked 1, and zbar = the mean of z. Low-leg raw weights are
   w_i = max(zbar - z_i, 0). High-leg raw weights are w_i = max(z_i - zbar, 0).
   Normalise each leg so its weights sum to 1.
5. Beta of the low leg: BL = sum of (normalised low weight * shrunk beta).
   Beta of the high leg: BH = the same sum over the high leg.
6. Raw portfolio: long the low leg at weight 1/BL and short the high leg at
   weight 1/BH. This is beta-neutral.
7. If gross exposure (1/BL + 1/BH) exceeds 2, multiply all weights by
   2/gross. Otherwise keep them. Net beta stays zero either way.
8. Hold until the next month-end, then recompute. Cash earns nothing. Weights
   on every other instrument, including SPY, are 0.

Implementation notes
* The window is the last 251 closes (250 daily returns), ending at the
  decision date. Rule 2 is read strictly: a stock with any missing close in
  the window (e.g. a recent listing) is dropped. This is stricter than the
  extraction note's "~240 valid returns"; the rules take precedence.
* Returns are computed as p_t / p_{t-1} - 1 on the window; correlation and
  standard deviations use the same 250 returns (sample statistics, ddof=1).
* Tied betas get the average rank (pandas "average"), which is deterministic
  and independent of column order.
* The rules do not cover a degenerate case (BL or BH not positive, fewer than
  two usable stocks, SPY with zero variance or missing data). Following the
  extraction note, the simplest choice is taken: go to cash.
* The engine's forced first decision is not a month-end; the same computation
  is applied to the window ending there.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
WINDOW = 250          # daily returns used for beta
SHRINK = 0.6          # weight on raw beta
PRIOR_BETA = 1.0      # shrinkage target
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        cash = {MARKET: 0.0}
        if len(prices) < WINDOW + 1 or MARKET not in prices.columns:
            return cash

        window = prices.iloc[-(WINDOW + 1):]
        if window[MARKET].isna().any():
            return cash

        # Rule 2: keep only stocks with a complete window.
        stocks = window.drop(columns=[MARKET])
        stocks = stocks.loc[:, stocks.notna().all()]
        if stocks.shape[1] < 2:
            return cash

        rets = (stocks / stocks.shift(1) - 1.0).iloc[1:]
        mkt = (window[MARKET] / window[MARKET].shift(1) - 1.0).iloc[1:]
        mkt_sd = float(mkt.std())
        if not math.isfinite(mkt_sd) or mkt_sd <= 0.0:
            return cash

        # Rule 3: raw and shrunk betas.
        raw_beta = rets.corrwith(mkt) * rets.std() / mkt_sd
        raw_beta = raw_beta[raw_beta.map(math.isfinite)]
        if len(raw_beta) < 2:
            return cash
        beta = SHRINK * raw_beta + (1.0 - SHRINK) * PRIOR_BETA

        # Rule 4: rank weights for each leg.
        z = beta.rank(method="average", ascending=True)
        zbar = float(z.mean())
        w_low = (zbar - z).clip(lower=0.0)
        w_high = (z - zbar).clip(lower=0.0)
        if w_low.sum() <= 0.0 or w_high.sum() <= 0.0:
            return cash
        w_low = w_low / w_low.sum()
        w_high = w_high / w_high.sum()

        # Rule 5: leg betas.
        b_low = float((w_low * beta).sum())
        b_high = float((w_high * beta).sum())
        if not (b_low > 0.0 and b_high > 0.0):
            return cash

        # Rules 6-7: beta-neutral legs, gross capped at 2.
        gross = 1.0 / b_low + 1.0 / b_high
        scale = MAX_GROSS / gross if gross > MAX_GROSS else 1.0
        port = (w_low / b_low - w_high / b_high) * scale

        out: dict[str, float] = {MARKET: 0.0}
        for ticker, w in port.items():
            wf = float(w)
            if wf != 0.0 and math.isfinite(wf):
                out[str(ticker)] = wf
        return out

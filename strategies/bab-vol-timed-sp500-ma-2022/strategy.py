"""Volatility-timed betting-against-beta on S&P 500 stocks.

Paper: Ma, T., Tee, K.-H. and Li, B. (2022), "Timing the volatility risk of beta
anomaly: Evidence from hedge fund strategies", International Review of
Financial Analysis. doi:10.1016/j.irfa.2022.102095

Rules (meta.json "rules"):
1. Universe: S&P 500 members on each decision date. Decide on the last session
   of each month; trades execute at the next close.
2. Beta: for each stock with a full 252-session history, compute daily returns
   on the last 252 sessions and regress them on SPY daily returns. Shrink the
   estimate: beta = 0.6*raw_beta + 0.4*1.
3. Rank stocks by beta. The long leg is the lowest-beta quintile and the short
   leg is the highest-beta quintile.
4. Beta-neutral weights: stock i in the long leg gets raw weight
   1/(beta_i*N_L), and stock j in the short leg gets raw weight
   -1/(beta_j*N_S) * (sum over long leg of beta_i/(beta_i*N_L) divided by sum
   over short leg of beta_j/(beta_j*N_S)), so that sum(w_i*beta_i) over longs
   = -sum(w_j*beta_j) over shorts. Then rescale all weights so that gross
   exposure is 1.0. This is the base portfolio.
5. Volatility timing: hold the base portfolio's current weights fixed and
   compute its hypothetical daily returns over the last 126 sessions. Realised
   vol = standard deviation of those returns over the last 63 sessions,
   annualised by sqrt(252). Downside vol = square root of the mean of squared
   negative daily returns over the same 63 sessions, annualised by sqrt(252)
   (zero returns count in the mean).
6. Risk measure = the average of realised vol and downside vol.
   Scale = 0.10 / risk measure, clipped to [0.25, 2.0].
   Final weights = scale * base weights, so gross exposure is at most 2.
7. SPY always has weight 0. No cash interest is earned on uninvested cash.

Implementation notes
* Stocks need 253 non-missing closes (252 daily returns) in the window; others
  are dropped. SPY is the market proxy and is never ranked or traded.
* Raw beta = cov(stock, SPY) / var(SPY) over the 252 daily returns (OLS slope).
* Quintile size = floor(n / 5); ties in beta are broken by ticker.
* Realised vol uses the sample standard deviation (ddof=1).
* If the risk measure is 0 or NaN, scale = 1. If there is not enough history
  (SPY incomplete, too few stocks) or a weight is not finite (a shrunk beta of
  exactly 0), no positions are held.
* A tiny final cap keeps gross exposure at most 2.0 against floating-point
  rounding; it never binds otherwise.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
BETA_WINDOW = 252
SHRINK = 0.6
PRIOR_BETA = 1.0
QUINTILES = 5
HYPO_WINDOW = 126
VOL_WINDOW = 63
TARGET_VOL = 0.10
MIN_SCALE = 0.25
MAX_SCALE = 2.0
MAX_GROSS = 2.0


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        if MARKET not in prices.columns or len(prices) < BETA_WINDOW + 1:
            return {}
        window = prices.iloc[-(BETA_WINDOW + 1):]
        if window[MARKET].isna().any():
            return {}
        stocks = window.drop(columns=[MARKET])
        stocks = stocks.loc[:, stocks.notna().all()]
        if stocks.shape[1] < QUINTILES:
            return {}

        rets = stocks / stocks.shift(1) - 1.0
        rets = rets.iloc[1:]
        mkt = window[MARKET] / window[MARKET].shift(1) - 1.0
        mkt = mkt.iloc[1:]

        mkt_dm = mkt - mkt.mean()
        var_m = float((mkt_dm ** 2).sum())
        if not var_m > 0.0:
            return {}
        raw_beta = (rets - rets.mean()).mul(mkt_dm, axis=0).sum() / var_m
        beta = SHRINK * raw_beta + (1.0 - SHRINK) * PRIOR_BETA

        table = pd.DataFrame({"beta": beta.to_numpy(), "ticker": beta.index})
        table = table.sort_values(["beta", "ticker"], kind="mergesort")
        n = len(table) // QUINTILES
        if n == 0:
            return {}
        longs = table.iloc[:n]
        shorts = table.iloc[-n:]

        b_l = pd.Series(longs["beta"].to_numpy(), index=longs["ticker"].to_numpy())
        b_s = pd.Series(shorts["beta"].to_numpy(), index=shorts["ticker"].to_numpy())
        w_l = 1.0 / (b_l * len(b_l))
        w_s_unit = 1.0 / (b_s * len(b_s))
        ratio = float((b_l * w_l).sum()) / float((b_s * w_s_unit).sum())
        w_s = -w_s_unit * ratio
        base = pd.concat([w_l, w_s])
        if not np.isfinite(base.to_numpy()).all():
            return {}
        gross = float(base.abs().sum())
        if not gross > 0.0:
            return {}
        base = base / gross

        hypo = rets[base.index].iloc[-HYPO_WINDOW:].mul(base, axis=1).sum(axis=1)
        recent = hypo.iloc[-VOL_WINDOW:]
        realised = float(recent.std()) * math.sqrt(252.0)
        downside = math.sqrt(float((recent.clip(upper=0.0) ** 2).mean())) * math.sqrt(252.0)
        risk = 0.5 * (realised + downside)
        if not math.isfinite(risk) or risk <= 0.0:
            scale = 1.0
        else:
            scale = min(max(TARGET_VOL / risk, MIN_SCALE), MAX_SCALE)

        final = base * scale
        total = float(final.abs().sum())
        if total > MAX_GROSS:
            final = final * (MAX_GROSS / total)

        out = {str(t): float(w) for t, w in final.items()}
        out[MARKET] = 0.0
        return out

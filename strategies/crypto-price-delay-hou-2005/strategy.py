"""Slow-to-react altcoins: price delay long-short in crypto.

Paper: Hou, K. and Moskowitz, T. J. (2005), "Market Frictions, Price Delay, and
the Cross-Section of Expected Returns", Review of Financial Studies 18(3),
981-1020. doi:10.1093/rfs/hhi023

Rules (meta.json "rules"):
1. The traded universe is 15 altcoins: ETH, XRP, LTC, BCH, ADA, XLM, TRX, XMR,
   DASH, ETC, NEO, ZEC, DOGE, BNB and LINK (all -USD pairs). BTC-USD is the
   market proxy and always has weight 0.
2. Decide at each month-end (the last calendar day of the month, on the crypto
   calendar).
3. Build non-overlapping weekly simple returns backwards from the decision date:
   take the daily closes at the decision date and every 7 calendar days before
   it, 57 closes in all, giving 56 consecutive weekly returns. The most recent
   week ends on the decision date.
4. For each altcoin, use the latest 52 weekly returns as observations. The
   regressors are Bitcoin's return in the same week and its returns in each of
   the 4 preceding weeks (lags 1 to 4, taken from the same 56-week series).
5. Run two ordinary least squares regressions with an intercept on those same 52
   observations. The restricted one uses only Bitcoin's same-week return. The
   unrestricted one uses the same-week return plus the 4 lags.
6. The delay score is D = 1 - R2_restricted / R2_unrestricted, using ordinary
   (unadjusted) R-squared. D lies between 0 and 1, and a higher value means a
   more delayed response.
7. A coin is eligible only if all 57 weekly closes exist and are positive, and
   its unrestricted R-squared is greater than 0. Bitcoin must also have all 57
   closes.
8. If fewer than 6 coins are eligible, hold nothing (all weights 0).
9. Otherwise sort the eligible coins by D and set k = floor(N / 3), where N is
   the number of eligible coins. Go long the k coins with the highest D, each
   with weight +0.5 / k. Go short the k coins with the lowest D, each with
   weight -0.5 / k.
10. All other coins have weight 0. The portfolio is dollar-neutral with 50% of
    NAV long and 50% short (gross exposure 100%), and is reset to these weights
    each month-end. Uninvested capital stays in cash.

Implementation notes
* The crypto calendar has one row per calendar day, so the weekly closes are
  the rows at positions -1 - 7*j for j = 0..56. This needs 393 rows; with fewer,
  all weights are 0.
* Missing closes are not forward-filled: a NaN at any of the 57 points makes the
  coin ineligible.
* A coin whose weekly returns have zero total sum of squares is skipped (its
  R-squared is undefined). D is clipped to [0, 1] against rounding error.
* Ties in D are broken by ticker name.
* The engine's one forced initial decision need not be a month-end. The same
  calculation is applied there, ending on that date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "BTC-USD"
DAYS_PER_WEEK = 7
WEEKLY_RETURNS = 56
OBSERVATIONS = 52
LAGS = 4
MIN_ELIGIBLE = 6
SIDE_WEIGHT = 0.5
ROWS_NEEDED = DAYS_PER_WEEK * WEEKLY_RETURNS + 1


def _r_squared(y: np.ndarray, regressors: np.ndarray, total_ss: float) -> float:
    """Unadjusted R-squared of an OLS regression of y with an intercept."""
    design = np.column_stack([np.ones(len(y)), regressors])
    coef = np.linalg.lstsq(design, y, rcond=None)[0]
    residual = y - design @ coef
    return 1.0 - float(residual @ residual) / total_ss


def _valid(closes: np.ndarray) -> bool:
    """True if every weekly close exists and is positive."""
    return bool(np.all(np.isfinite(closes)) and np.all(closes > 0.0))


class Strategy(BaseStrategy):
    universe = [
        "BTC-USD",
        "ETH-USD",
        "XRP-USD",
        "LTC-USD",
        "BCH-USD",
        "ADA-USD",
        "XLM-USD",
        "TRX-USD",
        "XMR-USD",
        "DASH-USD",
        "ETC-USD",
        "NEO-USD",
        "ZEC-USD",
        "DOGE-USD",
        "BNB-USD",
        "LINK-USD",
    ]
    rebalance = "M"
    lookback = ROWS_NEEDED

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}
        if len(prices) < ROWS_NEEDED:
            return target

        # Row positions of the 57 weekly closes, oldest first.
        last = len(prices) - 1
        positions = [last - DAYS_PER_WEEK * j for j in range(WEEKLY_RETURNS, -1, -1)]
        weekly = prices.iloc[positions]

        market_closes = weekly[MARKET].to_numpy(dtype=float)
        if not _valid(market_closes):
            return target
        market = market_closes[1:] / market_closes[:-1] - 1.0

        # Column j holds Bitcoin's return j weeks before each of the 52 observations.
        start = WEEKLY_RETURNS - OBSERVATIONS
        regressors = np.column_stack(
            [market[start - lag : WEEKLY_RETURNS - lag] for lag in range(LAGS + 1)]
        )

        delay: dict[str, float] = {}
        for ticker in self.universe:
            if ticker == MARKET:
                continue
            closes = weekly[ticker].to_numpy(dtype=float)
            if not _valid(closes):
                continue
            y = (closes[1:] / closes[:-1] - 1.0)[-OBSERVATIONS:]
            total_ss = float(((y - y.mean()) ** 2).sum())
            if total_ss <= 0.0:
                continue
            r2_full = _r_squared(y, regressors, total_ss)
            if not r2_full > 0.0:
                continue
            r2_restricted = _r_squared(y, regressors[:, :1], total_ss)
            score = 1.0 - r2_restricted / r2_full
            delay[ticker] = min(max(score, 0.0), 1.0)

        if len(delay) < MIN_ELIGIBLE:
            return target

        ranked = sorted(delay, key=lambda t: (delay[t], t))
        k = len(ranked) // 3
        for ticker in ranked[-k:]:
            target[ticker] = SIDE_WEIGHT / k
        for ticker in ranked[:k]:
            target[ticker] = -SIDE_WEIGHT / k
        return target

"""Weekly cross-asset futures reversal.

Paper: Ramiah, V., Mugwagwa, T. and Naughton, T. (2011), "Hot and Cold
Strategies: Australian Evidence", Review of Pacific Basin Financial Markets and
Policies. doi:10.1142/s0219091511002251
(The paper studies Australian shares. Applying its contrarian idea to futures is
an extension, implemented from the rules below.)

Rules (meta.json "rules"):
1. Decide on the last session of each week, using daily back-adjusted closes of
   the 17 futures up to and including that day.
2. For each market, compute the one-week return: the latest close divided by the
   close on the last session of the previous calendar week, minus 1.
3. For each market, compute daily volatility as the sample standard deviation of
   its last 60 daily returns, including the decision day.
4. The score is the one-week return divided by the daily volatility times the
   square root of 5.
5. A market is eligible only if it has a close on the decision date, a close for
   the previous week, at least 60 daily returns and a volatility above zero.
6. Rank the eligible markets by score. Let n be the number of eligible markets
   divided by 3, rounded down (5 when all 17 are eligible).
7. Go long the n markets with the lowest scores, each with a weight of +0.5/n of
   NAV.
8. Go short the n markets with the highest scores, each with a weight of -0.5/n
   of NAV.
9. All other markets have zero weight. Long notional is 50% and short notional
   is 50% of NAV (gross 100%).
10. If fewer than 6 markets are eligible, hold no positions.
11. Hold the positions until the next week-end decision, then recompute all
    weights.

Implementation notes
* The previous week's close is taken from the last row whose ISO (year, week)
  differs from that of the decision date, which handles holiday-shortened weeks.
  A market with no close on that session is not eligible.
* Daily returns are close over the previous row's close, minus 1, with no
  forward-filling: a missing close leaves the adjacent returns missing. The
  volatility uses the last 60 non-missing returns in the window.
* Ties in score are broken by the order of the universe list (stable sort).
* The engine's forced initial decision may fall mid-week; the return is then
  measured from the previous week's last close to that day.
* lookback = 90 sessions leaves room for the 60 returns when some are missing.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VOL_WINDOW = 60
WEEK_SESSIONS = 5
BUCKETS = 3
SIDE_NOTIONAL = 0.5
MIN_ELIGIBLE = 6


class Strategy(BaseStrategy):
    universe = [
        "ES=F", "NQ=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "HG=F", "ZC=F",
        "ZS=F", "ZW=F", "LE=F", "HE=F", "6E=F", "6J=F", "6B=F", "6A=F",
    ]
    rebalance = "W"
    lookback = 90

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {t: 0.0 for t in self.universe}

        year, week, _ = ctx.date.isocalendar()
        iso = prices.index.isocalendar()
        earlier_week = ((iso["year"] != year) | (iso["week"] != week)).to_numpy(dtype=bool)
        if not earlier_week.any():
            return target

        close = prices.iloc[-1]
        previous_close = prices.loc[earlier_week].iloc[-1]
        daily = prices / prices.shift(1) - 1.0

        scores: dict[str, float] = {}
        for ticker in self.universe:
            returns = daily[ticker].replace([np.inf, -np.inf], np.nan).dropna()
            if len(returns) < VOL_WINDOW:
                continue
            last = float(close[ticker])
            previous = float(previous_close[ticker])
            if not math.isfinite(last) or not math.isfinite(previous) or previous == 0.0:
                continue
            vol = float(returns.iloc[-VOL_WINDOW:].std(ddof=1))
            if not math.isfinite(vol) or vol <= 0.0:
                continue
            week_return = last / previous - 1.0
            scores[ticker] = week_return / (vol * math.sqrt(WEEK_SESSIONS))

        if len(scores) < MIN_ELIGIBLE:
            return target

        # Ascending by score; sorted() is stable, so ties keep universe order.
        ranked = sorted(scores, key=lambda t: scores[t])
        n = len(ranked) // BUCKETS
        for ticker in ranked[:n]:
            target[ticker] = SIDE_NOTIONAL / n
        for ticker in ranked[-n:]:
            target[ticker] = -SIDE_NOTIONAL / n
        return target

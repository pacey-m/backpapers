"""Weekly commodity futures skewness spread.

Paper: Chi, Y., El-Jahel, L. and Vu, T. (2026), "News Sentiment and Commodity
Futures Investing", Journal of Futures Markets. doi:10.2139/ssrn.7827262

Rules (meta.json "rules"):
1. Universe: 20 commodity futures, each held through its front contract with
   returns free of roll jumps: CL, BZ, NG, RB, HO, GC, SI, HG, PL, PA, ZC, ZS,
   ZW, ZL, GF, HE, KT, YO, CJ and TT.
2. On the last session of each week, compute for every market the skewness of
   its daily simple returns over the latest 252 sessions, as the third central
   moment divided by the second central moment to the power 1.5 (daily returns,
   the 252-session window and this formula are our choice for the paper's
   one-year skewness). A market is eligible only with a return on the decision
   date's window of at least 200 of those 252 sessions and a full 252 sessions
   of price history (our choice).
3. Invert the signal: rank eligible markets on minus skewness, so the most
   negatively skewed rank highest and the most positively skewed rank lowest.
4. Split the ranked markets into quartiles of k = floor(number eligible / 4)
   names (5 when all 20 are eligible). Go long the top quartile (lowest
   skewness) and short the bottom quartile (highest skewness), equal-weighted,
   with +100% of NAV spread over the longs and -100% over the shorts (equal
   weights and this sizing are our choice). Hold no position in the other
   markets, and stay fully in cash if fewer than 8 markets are eligible (our
   choice).
5. The signal is formed at the week's last close (normally Friday), positions
   are traded at the next session's close (normally Monday) and held for one
   week, until the following week's rebalance resets them to the new equal
   weights.

Implementation notes
* Returns are pct_change(fill_method=None) of the back-adjusted closes; the last
  252 rows up to and including the decision date are used, and missing returns
  are dropped market by market.
* Moments are population moments (ddof=0). A market with zero variance is skipped.
* "A full 252 sessions of price history" means the market's first valid price is
  at least 252 sessions before the decision date. lookback = 260 leaves a few
  spare rows, so a missing price at the start of the 252-session window does not
  by itself make an older market ineligible.
* Ties in skewness are broken by the order of the instrument list.
* Every call returns the full target, with zeros for markets not selected. The
  next-session execution is handled by the engine.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 252
MIN_RETURNS = 200
MIN_ELIGIBLE = 8
QUANTILES = 4
SIDE_GROSS = 1.0


class Strategy(BaseStrategy):
    universe = [
        "CL=F", "BZ=F", "NG=F", "RB=F", "HO=F",
        "GC=F", "SI=F", "HG=F", "PL=F", "PA=F",
        "ZC=F", "ZS=F", "ZW=F", "ZL=F",
        "GF=F", "HE=F",
        "KT=F", "YO=F", "CJ=F", "TT=F",
    ]
    rebalance = "W"
    lookback = 260

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        target = {ticker: 0.0 for ticker in self.universe}
        returns = prices.pct_change(fill_method=None).iloc[-WINDOW:]

        skews: list[tuple[float, int, str]] = []
        for order, ticker in enumerate(self.universe):
            priced = prices[ticker].notna().to_numpy()
            if not priced.any() or len(priced) - 1 - int(priced.argmax()) < WINDOW:
                continue
            values = returns[ticker].to_numpy(dtype=float)
            values = values[np.isfinite(values)]
            if len(values) < MIN_RETURNS:
                continue
            deviations = values - values.mean()
            m2 = float(np.mean(deviations ** 2))
            if m2 <= 0.0:
                continue
            m3 = float(np.mean(deviations ** 3))
            skews.append((m3 / m2 ** 1.5, order, ticker))

        if len(skews) < MIN_ELIGIBLE:
            return target

        ranked = sorted(skews)  # lowest skewness first, then instrument order
        k = len(ranked) // QUANTILES
        for _, _, ticker in ranked[:k]:
            target[ticker] = SIDE_GROSS / k
        for _, _, ticker in ranked[-k:]:
            target[ticker] = -SIDE_GROSS / k
        return target

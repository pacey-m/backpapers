"""Macro-forecast momentum across futures.

Paper: Chordia, T. and Shivakumar, L. (2002), "Momentum, Business Cycle, and
Time-varying Expected Returns", The Journal of Finance.
https://doi.org/10.1111/1540-6261.00449

Rules (meta.json "rules"):
1. Decide at the last session of each month, using only closes up to and
   including that date.
2. Form weekly closes for each future as the last available close of each
   calendar week; the decision date closes the latest week T, even if that week
   is incomplete. A weekly return is the ratio of consecutive weekly closes
   minus 1.
3. For every week t compute four predictors, where R26(X) is the return of X
   over the 26 weeks ending at t (weekly close at t divided by the weekly close
   at t-26, minus 1).
4. Predictor 1 (dividend yield proxy): minus R26(ES=F).
5. Predictor 2 (change in term spread proxy): R26(ZT=F)/1.9 minus R26(ZN=F)/7.0.
6. Predictor 3 (change in short rate proxy): minus R26(ZT=F)/1.9.
7. Predictor 4 (credit spread proxy): the sample standard deviation of the last
   26 weekly returns of ES=F ending at t.
8. For each of the 17 traded futures (all instruments except ZT=F), run an
   ordinary least squares regression with an intercept of its weekly return in
   week w on the four predictors measured at week w-1, over the 104 weeks
   w = T-103 to T.
9. The forecast is the fitted intercept plus the slopes times the predictors
   measured at week T. The score is this forecast divided by the sample
   standard deviation of the market's weekly returns over the same 104 weeks.
10. A market is eligible only if it has the 105 weekly closes needed for these
    returns. The predictors need 131 weekly closes of ES=F, ZT=F and ZN=F; if
    these are not available, or fewer than 9 markets are eligible, hold no
    position.
11. Rank eligible markets by score. With k equal to the number of eligible
    markets divided by 3, rounded down, go long the k highest scores and short
    the k lowest.
12. Within each leg, weight markets in proportion to the inverse of their
    104-week return standard deviation, scaled so the long weights sum to +1.0
    and the short weights sum to -1.0 (gross exposure 2.0). All other markets,
    and ZT=F, have weight 0.
13. Hold the weights until the next month-end.

Implementation notes
* Weeks are W-FRI periods; each column takes its last non-missing close in the
  week. Missing history is not filled.
* lookback = 660 sessions always spans at least 131 weeks (a week has at most
  five sessions).
* A single ranking is used, highest score first, with ties kept in instrument
  order: the longs are its first k names and the shorts its last k.
* A market with a zero or non-finite return standard deviation is ineligible.
* Under the engine's late-start rule, a market with a short history (RTY=F) can
  delay the start of the whole backtest until it fills the lookback window.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

INSTRUMENTS = [
    "ES=F", "NQ=F", "RTY=F", "ZN=F", "ZB=F", "CL=F", "NG=F", "GC=F", "SI=F",
    "HG=F", "ZC=F", "ZS=F", "ZW=F", "6E=F", "6J=F", "6B=F", "6A=F", "ZT=F",
]
EQUITY = "ES=F"
SHORT_NOTE = "ZT=F"
LONG_NOTE = "ZN=F"
TRADED = [t for t in INSTRUMENTS if t != SHORT_NOTE]

SHORT_DURATION = 1.9
LONG_DURATION = 7.0
SIGNAL_WEEKS = 26
REGRESSION_WEEKS = 104
MARKET_WEEKS = REGRESSION_WEEKS + 1
PREDICTOR_WEEKS = REGRESSION_WEEKS + SIGNAL_WEEKS + 1
MIN_MARKETS = 9
LEGS = 3


class Strategy(BaseStrategy):
    universe = list(INSTRUMENTS)
    rebalance = "M"
    lookback = 660

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        weekly = prices.groupby(prices.index.to_period("W-FRI")).last()
        if len(weekly) < PREDICTOR_WEEKS:
            return {}
        weekly = weekly.iloc[-PREDICTOR_WEEKS:]
        if weekly[[EQUITY, SHORT_NOTE, LONG_NOTE]].isna().any().any():
            return {}

        returns = weekly / weekly.shift(1) - 1.0
        trailing = weekly / weekly.shift(SIGNAL_WEEKS) - 1.0
        predictors = pd.DataFrame({
            "dividend_yield": -trailing[EQUITY],
            "term_spread": (trailing[SHORT_NOTE] / SHORT_DURATION
                            - trailing[LONG_NOTE] / LONG_DURATION),
            "short_rate": -trailing[SHORT_NOTE] / SHORT_DURATION,
            "credit_spread": returns[EQUITY].rolling(SIGNAL_WEEKS).std(ddof=1),
        })

        # Predictors at weeks T-104 .. T-1 explain returns at weeks T-103 .. T.
        lagged = predictors.iloc[-(REGRESSION_WEEKS + 1):-1].to_numpy(dtype=float)
        design = np.column_stack([np.ones(REGRESSION_WEEKS), lagged])
        latest = np.concatenate([[1.0], predictors.iloc[-1].to_numpy(dtype=float)])

        scores: dict[str, float] = {}
        vols: dict[str, float] = {}
        for ticker in TRADED:
            if weekly[ticker].iloc[-MARKET_WEEKS:].isna().any():
                continue
            y = returns[ticker].iloc[-REGRESSION_WEEKS:].to_numpy(dtype=float)
            vol = float(np.std(y, ddof=1))
            if not np.isfinite(vol) or vol <= 0.0:
                continue
            coef = np.linalg.lstsq(design, y, rcond=None)[0]
            score = float(latest @ coef) / vol
            if not np.isfinite(score):
                continue
            scores[ticker] = score
            vols[ticker] = vol

        if len(scores) < MIN_MARKETS:
            return {}

        # sorted() is stable, so ties stay in instrument order.
        ranked = sorted(scores, key=lambda t: -scores[t])
        k = len(ranked) // LEGS
        longs = ranked[:k]
        shorts = ranked[-k:]

        long_total = sum(1.0 / vols[t] for t in longs)
        short_total = sum(1.0 / vols[t] for t in shorts)
        target = {t: (1.0 / vols[t]) / long_total for t in longs}
        target.update({t: -(1.0 / vols[t]) / short_total for t in shorts})
        return target

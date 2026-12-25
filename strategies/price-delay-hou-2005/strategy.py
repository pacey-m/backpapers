"""Price delay premium: long slow reactors, short fast reactors.

Paper: Hou, K. and Moskowitz, T. J. (2005), "Market Frictions, Price Delay, and
the Cross-Section of Expected Returns", Review of Financial Studies 18(3),
981-1020. doi:10.1093/rfs/hhi023

Rules (meta.json "rules"):
1. The strategy is evaluated at the last session of each month. The formation
   date F is the most recent last session of June that is on or before the
   decision date (the decision date itself at the end of June). The delay measure
   uses only prices up to and including F.
2. Build weekly closes: for every calendar Wednesday on or before F, take the
   last adjusted close on or before that Wednesday. Keep the latest 57 weekly
   closes, giving 56 weekly simple returns. Do this for SPY (the market) and for
   every stock.
3. For each stock, use its latest 52 weekly returns as the dependent variable.
   Regress them by ordinary least squares with an intercept on the SPY return of
   the same week and the SPY returns of each of the 4 preceding weeks
   (unrestricted model). Record its R-squared, R2u.
4. Regress the same 52 stock returns with an intercept on the same-week SPY
   return only (restricted model). Record its R-squared, R2r.
5. Delay D = 1 - R2r / R2u. A higher D means lagged market returns explain more
   of the stock's movement, so its price is more delayed.
6. A stock is eligible if it is a member of the S&P 500 on the decision date, has
   a close on the decision date, has all 53 weekly closes needed for its 52
   returns up to F, has non-zero return variance and has R2u greater than zero.
7. Rank the eligible stocks by D. Let n be the number of eligible stocks divided
   by 10, rounded down. Hold the n stocks with the highest D long at +1/n each and
   the n stocks with the lowest D short at -1/n each (100% long, 100% short,
   gross exposure 2).
8. Every month-end, reapply the ranking from the same formation date F to the
   current index members and reset the positions to equal weights. The delay
   values change only at the next June formation; membership changes can alter
   which names fall in each tenth.
9. SPY and all other stocks have zero weight. If fewer than 100 stocks are
   eligible, hold no positions.

Implementation notes
* A weekly close is the last available close after the previous Wednesday and up
  to that Wednesday, so a holiday takes the previous session's close and a
  missing price is never carried over from an earlier week.
* lookback = 500 sessions, about the most the index price history (from 2016)
  allows. At some May month-ends the window starts a few sessions after the
  oldest SPY weekly close(s), which are needed only as market lags. The
  regression weeks lacking a lag are then dropped from both models (one or two
  of the 52). Stock closes are not affected.
* Ties in D are ordered by ticker name.
* The engine's forced initial decision is not a month-end; it uses the latest
  completed June formation like any other date.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MARKET = "SPY"
FORMATION_MONTH = 6
WEEKLY_CLOSES = 57
RETURN_WEEKS = 52
LAGS = 4
BUCKETS = 10
MIN_ELIGIBLE = 100


def _r_squared(design: np.ndarray, returns: np.ndarray, total: np.ndarray) -> np.ndarray:
    """R-squared of an OLS regression of each column of ``returns`` on ``design``."""
    beta = np.linalg.lstsq(design, returns, rcond=None)[0]
    residual = returns - design @ beta
    return 1.0 - (residual ** 2).sum(axis=0) / total


class Strategy(BaseStrategy):
    universe = ["SP500", "SPY"]
    rebalance = "M"
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        junes = prices.index[prices.index.month == FORMATION_MONTH]
        if ctx.date.month == FORMATION_MONTH and not ctx.is_month_end:
            junes = junes[junes.year < ctx.date.year]
        if len(junes) == 0:
            return {}
        formation = junes[-1]

        # Weekly closes on the latest 57 Wednesdays on or before F.
        wednesdays = pd.date_range(end=formation, periods=WEEKLY_CLOSES, freq="W-WED")
        in_span = (prices.index > wednesdays[0] - pd.Timedelta(days=7)) & (
            prices.index <= wednesdays[-1]
        )
        history = prices.loc[in_span]
        week = wednesdays.searchsorted(history.index, side="left")
        weekly = history.groupby(week).last().reindex(range(WEEKLY_CLOSES))

        # Market returns: same week and each of the 4 preceding weeks.
        market_close = weekly[MARKET].to_numpy(dtype=float)
        market = market_close[1:] / market_close[:-1] - 1.0
        lagged = np.column_stack(
            [market[LAGS - k : len(market) - k] for k in range(LAGS + 1)]
        )
        usable = np.isfinite(lagged).all(axis=1)
        if usable.sum() <= LAGS + 2:
            return {}

        # Stocks with all 53 weekly closes and a close on the decision date.
        stocks = [t for t in prices.columns if t != MARKET]
        closes = weekly[stocks].iloc[-(RETURN_WEEKS + 1):]
        complete = closes.notna().all() & prices[stocks].iloc[-1].notna()
        names = sorted(complete[complete].index)
        if len(names) < MIN_ELIGIBLE:
            return {}

        values = closes[names].to_numpy(dtype=float)
        returns = (values[1:] / values[:-1] - 1.0)[usable]
        varies = np.ptp(returns, axis=0) > 0.0
        names = [t for t, keep in zip(names, varies) if keep]
        returns = returns[:, varies]
        if len(names) < MIN_ELIGIBLE:
            return {}

        design = np.column_stack([np.ones(int(usable.sum())), lagged[usable]])
        total = ((returns - returns.mean(axis=0)) ** 2).sum(axis=0)
        r2_unrestricted = _r_squared(design, returns, total)
        r2_restricted = _r_squared(design[:, :2], returns, total)

        eligible = r2_unrestricted > 0.0
        count = int(eligible.sum())
        if count < MIN_ELIGIBLE:
            return {}

        delay = 1.0 - r2_restricted[eligible] / r2_unrestricted[eligible]
        ranked_names = [t for t, keep in zip(names, eligible) if keep]
        # Names are already alphabetical, so a stable sort breaks ties by ticker.
        order = np.argsort(delay, kind="stable")
        n = count // BUCKETS

        target = {ranked_names[i]: 1.0 / n for i in order[-n:]}
        target.update({ranked_names[i]: -1.0 / n for i in order[:n]})
        return target

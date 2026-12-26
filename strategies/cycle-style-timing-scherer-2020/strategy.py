"""Business-cycle long-short rotation across US equity style ETFs.

Paper: Scherer, B. and Apel, M. (2020), "Practical Applications of Business
Cycle-Related Timing of Alternative Risk Premia Strategies", The Journal of
Alternative Investments. doi:10.3905/jai.22.s3.027

Rules (meta.json "rules"):
1. Traded ETFs: MTUM, QUAL, USMV, VLUE, IWM, IWF, IWD, DVY, RSP, SPHB. All
   other tickers are used only for signals and always have weight 0.
2. Five daily indicator series: (a) ^TNX close minus ^IRX close; (b) ln(HYG /
   IEF); (c) ln(XLY / XLP); (d) ln(DBB / GLD); (e) minus ln(^VIX). Missing
   values are forward-filled.
3. Each indicator is standardised on each day as (value minus its mean over the
   last 126 sessions, including that day) divided by its standard deviation over
   the same 126 sessions. The composite is the equal-weighted average of the
   five standardised values.
4. Month-end values are those of the last session of each calendar month. The
   phase at month-end k uses the composite C(k) and its value three month-ends
   earlier, C(k-3): recovery if C(k) <= 0 and C(k) > C(k-3); expansion if
   C(k) > 0 and C(k) > C(k-3); slowdown if C(k) > 0 and C(k) <= C(k-3);
   contraction if C(k) <= 0 and C(k) <= C(k-3).
5. Every daily return after month-end k, up to and including month-end k+1, is
   labelled with the phase observed at month-end k. Only months whose phase can
   be computed from the available history (at most about 700 sessions) are
   labelled.
6. For each traded ETF, the daily active return is its daily simple return minus
   the equal-weighted average daily return of the ten traded ETFs on the same
   day.
7. On each month-end rebalance date, determine the current phase. For each ETF,
   compute the conditional Sharpe ratio as the mean divided by the standard
   deviation of its active returns over all past days labelled with the current
   phase (up to and including today), times the square root of 252.
8. Go long the three ETFs with the highest conditional Sharpe ratios at +1/3 of
   NAV each, and short the three with the lowest at -1/3 of NAV each (100% long,
   100% short). The other four have weight 0.
9. If fewer than 42 past daily returns are labelled with the current phase, hold
   no positions until the next rebalance. Positions are otherwise held until the
   next month-end.

Implementation notes
* lookback = 700 sessions. All indicators and rolling z-scores are computed on
  that window; standard deviations are sample standard deviations.
* The composite exists only when all five z-scores exist. A phase needs both
  C(k) and C(k-3).
* Month-ends are the last row of each calendar month in the window. The decision
  date is treated as the latest month-end (on the engine's forced initial
  decision, which is not a month-end, the latest close stands in for it).
* The ten-ETF average uses the ETFs that have a return on that day.
* An ETF without a valid conditional Sharpe ratio is excluded; with fewer than
  six valid ETFs no positions are held.
* Ties are broken by ticker in alphabetical order.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TRADED = ["MTUM", "QUAL", "USMV", "VLUE", "IWM", "IWF", "IWD", "DVY", "RSP", "SPHB"]
SIGNAL_ONLY = ["HYG", "IEF", "XLY", "XLP", "DBB", "GLD", "^TNX", "^IRX", "^VIX"]

Z_WINDOW = 126
PHASE_LAG_MONTHS = 3
MIN_PHASE_DAYS = 42
N_SIDE = 3
SIDE_WEIGHT = 1.0 / N_SIDE
ANNUALISATION = 252


class Strategy(BaseStrategy):
    universe = TRADED + SIGNAL_ONLY
    rebalance = "M"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {t: 0.0 for t in self.universe}

        indicators = pd.DataFrame(
            {
                "term": prices["^TNX"] - prices["^IRX"],
                "credit": np.log(prices["HYG"] / prices["IEF"]),
                "cyclical": np.log(prices["XLY"] / prices["XLP"]),
                "metals": np.log(prices["DBB"] / prices["GLD"]),
                "vix": -np.log(prices["^VIX"]),
            }
        ).ffill()
        rolling = indicators.rolling(Z_WINDOW, min_periods=Z_WINDOW)
        zscores = (indicators - rolling.mean()) / rolling.std()
        zscores = zscores.replace([np.inf, -np.inf], np.nan)
        composite = zscores.mean(axis=1, skipna=False)

        months = prices.index.to_period("M")
        is_month_end = ~months.duplicated(keep="last")
        current = pd.Series(composite.to_numpy()[is_month_end], index=months[is_month_end])
        earlier = current.shift(PHASE_LAG_MONTHS)
        # Phase code: 0 contraction, 1 recovery, 2 slowdown, 3 expansion.
        phase = (2.0 * (current > 0.0) + 1.0 * (current > earlier)).where(
            current.notna() & earlier.notna()
        )

        current_phase = phase.iloc[-1]
        if pd.isna(current_phase):
            return flat

        # Each day carries the phase observed at the previous month-end.
        labels = phase.shift(1).reindex(months).to_numpy()

        returns = prices[TRADED].pct_change(fill_method=None)
        active = returns.sub(returns.mean(axis=1), axis=0)
        in_phase = (labels == current_phase) & returns.notna().any(axis=1).to_numpy()
        if int(in_phase.sum()) < MIN_PHASE_DAYS:
            return flat

        sample = active.loc[in_phase]
        std = sample.std()
        sharpe = sample.mean() / std.where(std > 0.0) * math.sqrt(ANNUALISATION)
        sharpe = sharpe.replace([np.inf, -np.inf], np.nan).dropna()
        if len(sharpe) < 2 * N_SIDE:
            return flat

        ranked = sharpe.sort_index().sort_values(ascending=False, kind="stable")
        target = dict(flat)
        for ticker in ranked.index[:N_SIDE]:
            target[ticker] = SIDE_WEIGHT
        for ticker in ranked.index[-N_SIDE:]:
            target[ticker] = -SIDE_WEIGHT
        return target

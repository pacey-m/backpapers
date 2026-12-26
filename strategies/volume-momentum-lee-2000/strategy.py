"""Price momentum in high-volume industries.

Paper: Lee, C. M. C. and Swaminathan, B. (2000), "Price Momentum and Trading
Volume", The Journal of Finance. doi:10.1111/0022-1082.00280

Rules (meta.json "rules"):
1. The strategy decides once a month, at the close of the last NYSE session of
   the month, using one bar per day (close and volume). Orders fill at the next
   session's open. On every other day it makes no change.
2. Momentum signal: for each ETF, the total return over the last 126 sessions
   (close today divided by the close 126 sessions earlier, minus 1). No month is
   skipped.
3. Volume signal: for each ETF, daily dollar volume is close times share volume.
   Abnormal volume is the mean daily dollar volume over the last 126 sessions
   divided by the mean daily dollar volume over the 252 sessions before those
   126.
4. Only ETFs with at least 378 sessions of valid history are eligible.
5. First sort: rank the eligible ETFs by abnormal volume and keep the top half
   (13 of 26; round down if the number is odd). This is the high-volume group.
6. Second sort: within the high-volume group, rank by the momentum signal. The
   number per side is one third of the group, rounded down (4 of 13).
7. A monthly cohort is long the top third at +0.5 in total, equally weighted,
   and short the bottom third at -0.5 in total, equally weighted.
8. Holding period: the target portfolio is the simple average of the cohorts
   formed at the last six month-ends, including today's. Each cohort is computed
   with data available at its own formation date. If fewer than six past
   month-ends have enough history, average those that do.
9. Trade to these target weights each month-end. Positions in the same ETF from
   different cohorts net out. Capital not used stays in cash.

Implementation notes
* Intraday mode with daily bars and one "close" decision, which fills at the
  next session's open. Month-ends come from ctx.is_month_end. The engine's
  forced first decision is not a month-end, so nothing is traded then.
* Earlier cohorts are rebuilt from the price window on each decision, so no state
  is kept. lookback = 500 sessions covers 378 sessions for a cohort formed five
  month-ends ago (about 110 sessions back).
* "Valid history" means a positive close and positive volume on each of the 378
  sessions ending at the formation date.
* The engine adjusts volume for splits, as it does prices, so no correction is
  needed. Dollar volume uses the engine's adjusted close (splits and dividends).
* Ranking ties are broken by alphabetical ticker order.
* A cohort needs a high-volume group of at least three ETFs. If no month-end has
  a cohort, the target is all cash.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

MOMENTUM_SESSIONS = 126
RECENT_VOLUME_SESSIONS = 126
BASE_VOLUME_SESSIONS = 252
HISTORY_SESSIONS = RECENT_VOLUME_SESSIONS + BASE_VOLUME_SESSIONS
COHORTS = 6
SIDE_WEIGHT = 0.5


def form_cohort(close: pd.DataFrame, volume: pd.DataFrame) -> dict[str, float] | None:
    """Weights of the cohort formed on the last row of the HISTORY_SESSIONS window.

    Columns must be in ticker order, which the stable sorts use to break ties.
    """
    valid = ((close > 0) & (volume > 0)).all(axis=0)
    eligible = list(valid.index[valid])
    dollar = close[eligible] * volume[eligible]
    recent = dollar.iloc[-RECENT_VOLUME_SESSIONS:].mean()
    base = dollar.iloc[:BASE_VOLUME_SESSIONS].mean()
    abnormal = (recent / base).sort_values(ascending=False, kind="stable")
    high = sorted(abnormal.index[: len(eligible) // 2])
    per_side = len(high) // 3
    if per_side == 0:
        return None

    momentum = close[high].iloc[-1] / close[high].iloc[-1 - MOMENTUM_SESSIONS] - 1.0
    ranked = list(momentum.sort_values(ascending=False, kind="stable").index)
    weight = SIDE_WEIGHT / per_side
    cohort = {t: weight for t in ranked[:per_side]}
    cohort.update({t: -weight for t in ranked[-per_side:]})
    return cohort


class Strategy(BaseStrategy):
    universe = [
        "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY",
        "XBI", "XHB", "XME", "XOP", "XRT", "KBE", "KRE", "KIE", "SMH",
        "IBB", "ITA", "ITB", "IYT", "IGV", "IHI", "IYR", "GDX",
    ]
    rebalance = "I"
    decision_times = ["close"]
    bar = "1Day"
    fields = ["close", "volume"]
    lookback = 500

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if not ctx.is_month_end:
            return None

        tickers = sorted(self.universe)
        close = prices["close"][tickers]
        volume = prices["volume"][tickers]

        # Row positions of the last session of each month; the last row is today.
        month = np.asarray(prices.index.year * 12 + prices.index.month)
        month_ends = np.flatnonzero(np.append(month[1:] != month[:-1], True))

        cohorts = []
        for position in month_ends[-COHORTS:]:
            end = int(position) + 1
            if end < HISTORY_SESSIONS:
                continue
            start = end - HISTORY_SESSIONS
            cohort = form_cohort(close.iloc[start:end], volume.iloc[start:end])
            if cohort is not None:
                cohorts.append(cohort)

        if not cohorts:
            return {}

        target = {}
        for t in self.universe:
            total = sum(cohort.get(t, 0.0) for cohort in cohorts)
            target[t] = round(float(total) / len(cohorts), 12)
        return target

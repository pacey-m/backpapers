"""Tactical rotation across hedge fund styles by probability of positive returns.

Paper: Anand, G., Maier, T., Kutsarov, I. and Storr, M. (2011), "Importance of
Tactical Strategy Allocation on Fund-of-Hedge-Funds Allocations", The Journal of
Wealth Management 14(2). doi:10.3905/jwm.2011.14.2.049

Rules (meta.json "rules"):
1. The universe is seven ETFs standing for hedge fund styles: FTLS, BTAL, MNA,
   WTMF, QAI, CWB and HYG.
2. Decide at the last session of each month, using adjusted daily closes up to
   and including that day.
3. For each ETF, take the most recent 505 daily closes and compute every
   overlapping 21-session simple return inside that window,
   close[t] / close[t-21] - 1 (484 returns).
4. An ETF's score is the share of those returns that are strictly greater than
   zero, an empirical estimate of its probability of a positive one-month return.
5. An ETF is eligible for ranking only if it has all 505 closes.
6. Rank the eligible ETFs by score, highest first. Break ties by the higher
   average of the 484 returns.
7. Take the top three. Give each one a weight of one third of NAV if its score is
   above 0.5. Otherwise leave that third in cash, without passing it to another
   ETF.
8. All other ETFs get zero weight. There is no leverage and no short selling.
   Hold the weights until the next month-end.

Implementation notes
* "All 505 closes" means 505 non-missing values in the trailing 505 rows.
  Missing prices are not forward-filled.
* If fewer than three ETFs are eligible, each selected ETF still gets exactly
  one third and the rest stays in cash. If none is eligible, all weights are zero.
* If two ETFs tie on both score and average return, they are ordered by ticker.
* The engine's one forced initial decision is not a month-end; there the window
  simply ends at the latest close.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

WINDOW = 505
RETURN_HORIZON = 21
TOP_N = 3
SLOT = 1.0 / TOP_N
MIN_SCORE = 0.5


class Strategy(BaseStrategy):
    universe = ["FTLS", "BTAL", "MNA", "WTMF", "QAI", "CWB", "HYG"]
    rebalance = "M"
    lookback = WINDOW

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        window = prices.iloc[-WINDOW:]
        ranked: list[tuple[float, float, str]] = []
        for ticker in self.universe:
            closes = window[ticker]
            if int(closes.count()) < WINDOW:
                continue
            returns = (closes / closes.shift(RETURN_HORIZON) - 1.0).iloc[RETURN_HORIZON:]
            score = float((returns > 0.0).mean())
            average = float(returns.mean())
            ranked.append((score, average, ticker))

        ranked.sort(key=lambda item: (-item[0], -item[1], item[2]))

        target = {ticker: 0.0 for ticker in self.universe}
        for score, _, ticker in ranked[:TOP_N]:
            if score > MIN_SCORE:
                target[ticker] = SLOT
        return target

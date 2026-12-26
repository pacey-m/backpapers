"""Crypto crash-linkage timing.

Paper: Bibi, F., Malik, M. U., Ajmal, M. M. and Khan, N. (2026), "On-Chain
Contagion Intelligence for Hybrid Portfolio Construction: A Temporal
Heterogeneous Graph Transformer with Decision-Focused, Liquidity-Adjusted CVaR
Optimization across Tokenized and Traditional Assets", Journal of Innovative
Research in Management Sciences 7(4). doi:10.62270/jimrs.v7i4.16
(The timing rule is derived from the paper's suggestion; the paper does not
test it.)

Rules (meta.json "rules"):
1. Universe: BTC-USD, ETH-USD and LTC-USD daily closes on the 7-day crypto
   calendar. Decide at the last calendar day of each month.
2. Daily returns are simple close-to-close returns. The tail-linkage measure at
   a given date uses the last 180 daily returns ending on that date (181
   closes), and only dates where all three coins have a price.
3. For each coin, mark as its tail days the 18 days (the worst 10%) with the
   lowest returns within that 180-day window. If returns tie, take the earlier
   date first.
4. For each of the three coin pairs (BTC-ETH, BTC-LTC, ETH-LTC), the pair's
   linkage is the number of days that are tail days for both coins, divided
   by 18.
5. The tail-linkage measure is the simple average of the three pair linkages,
   so it lies between 0 and 1.
6. At each decision, compute the measure at the current month-end and at each of
   the 12 preceding month-ends (last calendar day of each month), each with its
   own 180-day window. The threshold is the median of the 12 preceding values;
   the current value is not included in it.
7. If the current measure is less than or equal to the threshold, hold 1/3 of
   NAV in each of BTC-USD, ETH-USD and LTC-USD (100% invested). If it is
   strictly above the threshold, hold nothing (all cash).
8. Until all 12 preceding values and the current value can be computed with full
   180-day windows, hold nothing.
9. The basket is reset to equal weights at every month-end on which it is held.
   No leverage and no short positions. The rule is expected to be out of the
   market somewhat less than half of the time.

Implementation notes
* Rows with any missing price are dropped before returns are computed.
* A month-end is the last date of a calendar month in the price index. The
  decision date is the current month-end. (The engine's one forced initial
  decision is not a month-end; there the latest date stands in for it.)
* The measure takes discrete values (multiples of 1/54), so the comparison with
  the median uses a small tolerance.
* lookback = 580 days: a month-end decision needs at most 547 closes (366 days
  back to the 12th preceding month-end plus 181), and the forced mid-month
  decision needs up to about 30 more.
* Being out of the market, including during warm-up, is returned as explicit
  zero weights.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

COINS = ["BTC-USD", "ETH-USD", "LTC-USD"]
PAIRS = [(0, 1), (0, 2), (1, 2)]
WINDOW = 180
TAIL_DAYS = 18
PRIOR_MONTHS = 12
TOLERANCE = 1e-12


def tail_linkage(window: np.ndarray) -> float:
    """Average pairwise share of coinciding tail days (rows = days, in date order)."""
    tail = np.zeros(window.shape, dtype=bool)
    for k in range(window.shape[1]):
        worst = np.argsort(window[:, k], kind="stable")[:TAIL_DAYS]
        tail[worst, k] = True
    links = [np.sum(tail[:, a] & tail[:, b]) / TAIL_DAYS for a, b in PAIRS]
    return float(sum(links) / len(links))


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD", "LTC-USD"]
    rebalance = "M"
    lookback = 580

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        flat = {coin: 0.0 for coin in COINS}
        closes = prices[COINS].dropna()
        returns = closes.pct_change().iloc[1:]
        if len(returns) < WINDOW:
            return flat

        months = returns.index.to_period("M")
        current_month = months[-1]
        # Row positions of the current date and of the 12 preceding month-ends.
        ends = [len(returns) - 1]
        for back in range(1, PRIOR_MONTHS + 1):
            rows = np.flatnonzero(months == current_month - back)
            if len(rows) == 0:
                return flat
            ends.append(int(rows[-1]))
        if min(ends) + 1 < WINDOW:
            return flat

        values = returns.to_numpy()
        measures = [tail_linkage(values[end + 1 - WINDOW : end + 1]) for end in ends]
        current = measures[0]
        threshold = float(np.median(measures[1:]))
        if current <= threshold + TOLERANCE:
            return {coin: 1.0 / len(COINS) for coin in COINS}
        return flat

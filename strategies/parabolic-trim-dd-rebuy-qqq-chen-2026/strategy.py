"""Parabolic-spike gain trim with staged drawdown re-entry (EWT).

Paper: Chen, C.-A. (2026), "Decoupling Take-Profit, Reset Rules, and Reinvestment
Anchors in Long-Horizon ETF Dollar-Cost Averaging", Zenodo.
doi:10.5281/zenodo.25409579

Rules (meta.json "rules"):
1. Trade only EWT, long only. The core position is never exited on weakness; the
   overlay only moves a small part of it between the ETF and cash. Expected
   behaviour: almost always 100% invested, cash rarely above 15% and about 1% on
   average, so it is essentially never out of the market.
2. Each day, rebuild the account from the price history supplied (at most 700
   sessions). The cost basis comes from virtual equal-money purchases, one a month
   on the first session on or after the 15th, starting at the beginning of that
   history. The average cost A on any day is the number of purchases so far
   divided by the sum of 1/price at those purchases. The unrealised gain is
   G = max(0, 1 - A/price) x E, where E is the value held in the ETF. The overlay
   is replayed from the 253rd session of the history to today, starting with
   E = 1, cash C = 0, all sell tiers unlocked and no cooldown running; E moves
   with the daily return and C earns nothing.
3. On each replayed day compute Bias = close / 20-session simple average of closes
   (including today) - 1, and DD = close / highest close of the last 252 sessions
   (including today) - 1.
4. Sell ladder: the tiers are Bias at or above +10%, +18% and +28%, harvesting
   10%, 20% and 30% of the unrealised gain G respectively. If the highest tier
   reached today is still unlocked, sell that tier's share of G (moving it from E
   to C) and lock that tier and all lower ones.
5. Cap every sale so that cash never exceeds 15% of total wealth: the amount sold
   is at most 0.15 x (E + C) - C, and nothing is sold if that is zero or less. A
   tier counts as used only if an amount above zero was sold.
6. Each sell tier fires at most once per advance. All tiers unlock again when Bias
   is at or below 0 or DD is at or below -8%; apply this unlock before testing
   for a sale.
7. Cooldown of 21 sessions: after a sale, no further sale for 21 sessions, and
   after a re-purchase, no further re-purchase for 21 sessions (the two sides
   counted separately).
8. Re-entry: when C is above zero, the buy cooldown has passed and no sale was
   made that day, move part of the remaining cash back into the ETF according to
   DD: 25% of it if DD is at or below -15%, 40% if at or below -25%, 60% if at or
   below -35% (only the deepest tier reached applies, and a tier may fire again
   after the cooldown).
9. The target weight in EWT for today is E / (E + C) at the end of the replay,
   returned every day; the rest of the capital stays in cash.

Implementation notes
* Stateless: every call replays the account from the supplied closes only, after
  dropping missing values. With 252 or fewer closes the weight is 1.0.
* A cooldown has passed when the current session is at least 21 sessions after the
  last trade on that side.
* The monthly purchase is the first session in the supplied history with day of
  month >= 15. If a completed month has none, its purchase is made on the first
  session of the next month, which still gets its own purchase too.
* No cost is deducted inside the replay; the engine charges trading costs.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWT"
PURCHASE_DAY = 15
REPLAY_START = 252          # 0-based index of the 253rd session
SMA_WINDOW = 20
HIGH_WINDOW = 252
SELL_TIERS = ((0.10, 0.10), (0.18, 0.20), (0.28, 0.30))     # (Bias threshold, share of G)
BUY_TIERS = ((-0.35, 0.60), (-0.25, 0.40), (-0.15, 0.25))   # (DD threshold, share of C), deepest first
CASH_CAP = 0.15
UNLOCK_BIAS = 0.0
UNLOCK_DD = -0.08
COOLDOWN = 21


def average_cost(close: np.ndarray, index: pd.DatetimeIndex) -> np.ndarray:
    """Average cost of the virtual monthly purchases on each day (NaN before the first)."""
    purchases = np.zeros(len(close))
    bought = False
    for i in range(len(close)):
        if i > 0 and index[i].month != index[i - 1].month:
            if not bought:
                purchases[i] += 1.0
            bought = False
        if not bought and index[i].day >= PURCHASE_DAY:
            purchases[i] += 1.0
            bought = True
    count = np.cumsum(purchases)
    units = np.cumsum(purchases / close)
    return np.divide(count, units, out=np.full(len(close), np.nan), where=units > 0.0)


class Strategy(BaseStrategy):
    universe = ["EWT"]
    rebalance = "D"
    lookback = 700

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        series = prices[TICKER].dropna()
        close = np.asarray(series, dtype=float)
        n = len(close)
        if n <= REPLAY_START:
            return {TICKER: 1.0}

        cost = average_cost(close, series.index)
        invested = 1.0
        cash = 0.0
        locked = 0              # number of sell tiers locked, counted from the lowest
        last_sale = -COOLDOWN
        last_buy = -COOLDOWN

        for u in range(REPLAY_START, n):
            invested *= close[u] / close[u - 1]
            bias = close[u] / close[u - SMA_WINDOW + 1 : u + 1].mean() - 1.0
            drawdown = close[u] / close[u - HIGH_WINDOW + 1 : u + 1].max() - 1.0

            if bias <= UNLOCK_BIAS or drawdown <= UNLOCK_DD:
                locked = 0

            sold = False
            if u - last_sale >= COOLDOWN:
                tier = sum(1 for threshold, _ in SELL_TIERS if bias >= threshold)
                if tier > locked:
                    gain = 0.0
                    if not np.isnan(cost[u]):
                        gain = max(0.0, 1.0 - cost[u] / close[u]) * invested
                    room = CASH_CAP * (invested + cash) - cash
                    amount = min(SELL_TIERS[tier - 1][1] * gain, room)
                    if amount > 0.0:
                        invested -= amount
                        cash += amount
                        locked = tier
                        last_sale = u
                        sold = True

            if not sold and cash > 0.0 and u - last_buy >= COOLDOWN:
                for threshold, share in BUY_TIERS:
                    if drawdown <= threshold:
                        amount = share * cash
                        invested += amount
                        cash -= amount
                        last_buy = u
                        break

        return {TICKER: float(invested / (invested + cash))}

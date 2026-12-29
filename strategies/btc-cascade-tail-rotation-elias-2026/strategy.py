"""Bitcoin-gated rotation down the crypto cascade.

Paper: Elias, M. E.-E. and Elias, M. E. E. E. (2026), "Timing the Window: A gated
regime engine for issuance and rotation in crypto-asset markets", Zenodo working
paper. doi:10.5281/zenodo.24284380

Rules (meta.json "rules"):
1. Coins are split into tiers: tier 0 is BTC-USD; tier 1 is ETH-USD; tier 2 is
   XRP-USD, BCH-USD, LTC-USD, ADA-USD, XLM-USD, BNB-USD, LINK-USD and TRX-USD in
   equal weight. Decisions are made daily on UTC closes.
2. Expansion regime: U = 1 if today's BTC close is above the BTC close 90
   calendar days earlier, otherwise U = 0.
3. Ratio stretch: x = ln(BTC close) - ln(ETH close). The axis is the mean of x
   over the last 365 daily closes, including today. The stretch condition holds
   if x minus the axis is at least ln(1.30).
4. Rotation depth: for each tier, take the 30-day return (for tier 2, the mean
   of its members' 30-day returns) and subtract BTC's 30-day return. A tier is
   active if this excess is above 0. Depth D = 0 if tier 1 is not active, 1 if
   tier 1 is active and tier 2 is not, and 2 if both are active.
5. Lag test for tier k (1 or 2): use non-overlapping 7-day log returns ending
   today, today-7, and so on (tier 2's return is the mean of its members' log
   returns). For each lag L from 0 to 4 weeks, correlate BTC's return in week t
   with tier k's return in week t+L, over the 26 most recent weeks t+L. The test
   passes if the L with the highest correlation is greater than 0.
6. Move down the cascade: the target tier is k = D + 1 (only when D is 0 or 1).
   Hold tier k with 100% of NAV (tier 2 split equally) if all of these hold:
   U = 1; the stretch condition holds; depth today is at least the depth 7 days
   earlier; and tier k passes the lag test.
7. If U = 1 but any other condition fails, or D = 2, hold 100% BTC-USD.
8. If U = 0, hold 100% cash. Trade only when the target holding (cash, BTC, ETH
   or tier 2) changes.

Implementation notes
* One row of ``prices`` is one calendar day, so "n days earlier" is n rows back.
* Nothing is held until 365 closes of BTC and ETH exist (the ratio axis), which
  also covers the 90-day regime and the 30 weekly returns (26 plus 4 lags).
* A tier-2 coin without data is left out of the averages, and the tier-2 weight
  is split equally among the coins priced today.
* The depth 7 days earlier uses the same formula on data ending 7 rows back.
* Ties in the maximum lag correlation go to the smallest lag. An undefined
  correlation is ignored; if none is defined, the lag test fails.
* The current state is read from ``ctx.holdings``. If the target state is
  unchanged, ``None`` is returned, so holdings drift and are not rebalanced
  (including within the tier-2 group).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

BTC = "BTC-USD"
ETH = "ETH-USD"
TIER2 = [
    "XRP-USD",
    "BCH-USD",
    "LTC-USD",
    "ADA-USD",
    "XLM-USD",
    "BNB-USD",
    "LINK-USD",
    "TRX-USD",
]

REGIME_DAYS = 90
AXIS_DAYS = 365
STRETCH = math.log(1.30)
RETURN_DAYS = 30
DEPTH_COMPARE_DAYS = 7
WEEK_DAYS = 7
MAX_LAG_WEEKS = 4
CORR_WEEKS = 26
WEEKLY_RETURNS = CORR_WEEKS + MAX_LAG_WEEKS


def rotation_depth(prices: pd.DataFrame) -> int:
    """Depth D (0, 1 or 2) on the last row of ``prices``."""
    ret = prices.iloc[-1] / prices.iloc[-1 - RETURN_DAYS] - 1.0
    if not ret[ETH] - ret[BTC] > 0.0:
        return 0
    if not ret[TIER2].mean() - ret[BTC] > 0.0:
        return 1
    return 2


def passes_lag_test(prices: pd.DataFrame, tier: int) -> bool:
    """True if tier ``tier`` follows BTC with its best correlation at a lag above 0."""
    weekly = prices.iloc[::-1].iloc[::WEEK_DAYS].iloc[: WEEKLY_RETURNS + 1].iloc[::-1]
    returns = np.log(weekly).diff().iloc[1:]
    if len(returns) < WEEKLY_RETURNS:
        return False
    btc = returns[BTC].to_numpy(dtype=float)
    follower_series = returns[ETH] if tier == 1 else returns[TIER2].mean(axis=1)
    follower = follower_series.to_numpy(dtype=float)[-CORR_WEEKS:]

    correlations = []
    for lag in range(MAX_LAG_WEEKS + 1):
        leader = pd.Series(btc[WEEKLY_RETURNS - CORR_WEEKS - lag : WEEKLY_RETURNS - lag])
        corr = float(leader.corr(pd.Series(follower)))
        correlations.append(corr if math.isfinite(corr) else -math.inf)

    # argmax takes the first maximum, so ties go to the smallest lag.
    return int(np.argmax(correlations)) > 0


class Strategy(BaseStrategy):
    universe = [BTC, ETH] + TIER2
    rebalance = "D"
    lookback = AXIS_DAYS

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        flat = {t: 0.0 for t in self.universe}
        if len(prices) < AXIS_DAYS:
            return flat
        ratio = np.log(prices[BTC].iloc[-AXIS_DAYS:]) - np.log(prices[ETH].iloc[-AXIS_DAYS:])
        if not bool(ratio.notna().all()):
            return flat

        target = self._target(prices, ratio)
        if target == self._current(ctx):
            return None

        if target == "btc":
            flat[BTC] = 1.0
        elif target == "eth":
            flat[ETH] = 1.0
        elif target == "tier2":
            today = prices.iloc[-1]
            members = [t for t in TIER2 if math.isfinite(float(today[t]))]
            for t in members:
                flat[t] = 1.0 / len(members)
        return flat

    def _target(self, prices: pd.DataFrame, ratio: pd.Series) -> str:
        """Target state: "cash", "btc", "eth" or "tier2"."""
        btc = prices[BTC]
        if not btc.iloc[-1] > btc.iloc[-1 - REGIME_DAYS]:
            return "cash"

        stretched = float(ratio.iloc[-1] - ratio.mean()) >= STRETCH
        depth = rotation_depth(prices)
        if not stretched or depth >= 2:
            return "btc"
        if depth < rotation_depth(prices.iloc[:-DEPTH_COMPARE_DAYS]):
            return "btc"

        tier = depth + 1
        if not passes_lag_test(prices, tier):
            return "btc"
        return "eth" if tier == 1 else "tier2"

    def _current(self, ctx: Context) -> str:
        """State implied by the positions held now."""
        held = {t for t, w in ctx.holdings.items() if w != 0.0}
        if not held:
            return "cash"
        if held == {BTC}:
            return "btc"
        if held == {ETH}:
            return "eth"
        if held <= set(TIER2):
            return "tier2"
        return "mixed"

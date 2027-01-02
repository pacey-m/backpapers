"""Month-end rebalancing flow: equities versus bonds.

Paper: Lee, J. (2026), "Two Frequencies of Institutional Friction: Path-Efficient
Cross-Asset Momentum and Month-End Rebalancing Flows", Zenodo.
doi:10.5281/zenodo.25828536

Rules (meta.json "rules"):
1. Two baskets are traded: equities (SPY, IWM, EFA, EEM) and bonds (TLT, IEF,
   LQD). All returns are daily close-to-close returns of adjusted closes.
2. Let T be the last NYSE session of the month. The signal is computed once a
   month, at the close of session T-6 (the session with exactly six sessions
   after it in the month), so the order fills at the T-5 close. For each session
   from the first of the month through T-6, average the returns within each
   basket with equal weights and compound these averages. The gap is the
   compounded equity return minus the compounded bond return.
3. The signal is s = -tanh(gap / 0.04). It is negative when equities lead (short
   equities, long bonds) and positive when equities lag (long equities, short
   bonds).
4. For each ETF, volatility is the standard deviation of its last 60 daily
   returns up to the signal date, times the square root of 252, with a floor of
   0.04.
5. Within each basket, ETF weights are proportional to inverse volatility and
   sum to 1. The basket volatility is the weighted sum of its ETFs' volatilities
   using these weights.
6. Each leg's notional is 0.5 x 0.22 / basket volatility, clipped to between
   0.15 and 0.85. If |s| x (equity notional + bond notional) exceeds 1.50, scale
   both notionals down proportionally so that it equals 1.50.
7. Each equity ETF gets weight s x equity notional x its basket weight. Each bond
   ETF gets weight -s x bond notional x its basket weight. The positions are held
   unchanged (no resizing) so that they earn the returns of sessions T-4 through
   T.
8. At the close of session T-1, set all weights to zero so the exit fills at the
   T close. The portfolio stays fully in cash at all other times, which is about
   three quarters of all sessions.

Implementation notes
* The number of sessions left in the month is ctx.sessions_left_in_month, taken
  from the NYSE schedule (published in advance, so not look-ahead).
  6 left: compute and send the new weights. 2 to 5 left: return None (hold).
  Otherwise (T-1, T, and seven or more left): all weights zero.
* The month-to-date returns are those of the rows in the decision date's calendar
  month, so the first one is measured from the previous month's last close.
* The 60 returns include the decision date's return. The standard deviation is
  the sample standard deviation.
* With fewer than 61 closes, or a missing price among them, stay in cash.
"""
from __future__ import annotations

import math

import pandas as pd

from engine.interface import BaseStrategy, Context

EQUITIES = ["SPY", "IWM", "EFA", "EEM"]
BONDS = ["TLT", "IEF", "LQD"]
SIGNAL_SESSIONS_LEFT = 6
LAST_HOLD_SESSIONS_LEFT = 2
GAP_SCALE = 0.04
VOL_WINDOW = 60
VOL_FLOOR = 0.04
LEG_FRACTION = 0.5
TARGET_VOL = 0.22
MIN_NOTIONAL = 0.15
MAX_NOTIONAL = 0.85
MAX_GROSS = 1.50


class Strategy(BaseStrategy):
    universe = EQUITIES + BONDS
    rebalance = "D"
    lookback = 80

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        left = ctx.sessions_left_in_month
        if LAST_HOLD_SESSIONS_LEFT <= left < SIGNAL_SESSIONS_LEFT:
            return None

        flat = {t: 0.0 for t in self.universe}
        if left != SIGNAL_SESSIONS_LEFT or len(prices) < VOL_WINDOW + 1:
            return flat

        closes = prices[self.universe].iloc[-(VOL_WINDOW + 1):]
        if closes.isna().any().any():
            return flat
        returns = closes.pct_change().iloc[1:]

        index = returns.index
        month = returns[(index.year == ctx.date.year) & (index.month == ctx.date.month)]
        equity_return = float((1.0 + month[EQUITIES].mean(axis=1)).prod()) - 1.0
        bond_return = float((1.0 + month[BONDS].mean(axis=1)).prod()) - 1.0
        signal = -math.tanh((equity_return - bond_return) / GAP_SCALE)

        vol = (returns.std(ddof=1) * math.sqrt(252.0)).clip(lower=VOL_FLOOR)
        equity_mix, equity_notional = self._leg(vol[EQUITIES])
        bond_mix, bond_notional = self._leg(vol[BONDS])

        gross = abs(signal) * (equity_notional + bond_notional)
        if gross > MAX_GROSS:
            equity_notional *= MAX_GROSS / gross
            bond_notional *= MAX_GROSS / gross

        target = {t: float(signal * equity_notional * equity_mix[t]) for t in EQUITIES}
        target.update({t: float(-signal * bond_notional * bond_mix[t]) for t in BONDS})
        return target

    def _leg(self, vol: pd.Series) -> tuple[pd.Series, float]:
        """Inverse-volatility weights within a basket and the basket's notional."""
        inverse = 1.0 / vol
        mix = inverse / inverse.sum()
        basket_vol = float((mix * vol).sum())
        notional = LEG_FRACTION * TARGET_VOL / basket_vol
        return mix, min(max(notional, MIN_NOTIONAL), MAX_NOTIONAL)

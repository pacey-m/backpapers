"""Lunar waxing-half rule on E-mini S&P 500 futures.

Paper: Lee, M-T., Lee, M-L., Chiu, B-H. and Lee, C-L. (2014), "Do lunar phases
affect US REIT returns?", Investment Analysts Journal.
doi:10.1080/10293523.2014.11082570

Rules (meta.json "rules"):
1. Each session, compute the moon phase for the decision date's calendar day.
   Use a mean synodic month of 29.530588853 days and a reference new moon at
   2000-01-06 18:14 UTC. Take elapsed days since the reference at 12:00 UTC of
   the decision date and let phase = (elapsed mod 29.530588853) / 29.530588853,
   in [0,1).
2. If phase < 0.5 (waxing half, new moon to full moon), the target weight in
   ES=F is +1.0. Otherwise (waning half, full moon to new moon) the target
   weight is 0 (flat, cash).
3. Rebalance daily (D). Trades execute at the next session close under the
   engine rules. No shorting and no leverage above 1.0.
4. Expected to be out of the market about half the time.

Implementation notes
* The phase depends only on the decision date's calendar day (year, month,
  day), taken at 12:00 UTC; prices are not used for the signal.
* The rule is an on/off switch, so it is implemented as entry/exit: when the
  current position already matches the signal (long during the waxing half,
  flat during the waning half), the strategy returns None and the position is
  kept without trading. ES=F is bought at +1.0 when the waxing half starts and
  closed to 0 when the waning half starts. Between switches the long position
  drifts with its price rather than being reset to exactly 1.0 every day; this
  avoids daily cost from re-sending the same target.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "ES=F"
SYNODIC_MONTH = 29.530588853
REFERENCE_NEW_MOON = pd.Timestamp("2000-01-06 18:14:00")  # UTC
WAXING_CUTOFF = 0.5
LONG_WEIGHT = 1.0


def moon_phase(date: pd.Timestamp) -> float:
    """Mean-synodic moon phase in [0, 1) at 12:00 UTC of the given calendar day."""
    noon = pd.Timestamp(year=date.year, month=date.month, day=date.day, hour=12)
    elapsed = (noon - REFERENCE_NEW_MOON) / pd.Timedelta(days=1)
    return (elapsed % SYNODIC_MONTH) / SYNODIC_MONTH


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 5

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        waxing = moon_phase(ctx.date) < WAXING_CUTOFF
        held = ctx.holdings.get(TICKER, 0.0) > 0.0
        if waxing == held:
            return None
        return {TICKER: LONG_WEIGHT if waxing else 0.0}

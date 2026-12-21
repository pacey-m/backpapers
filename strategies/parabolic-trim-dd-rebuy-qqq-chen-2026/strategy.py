"""Parabolic-spike trim with drawdown re-entry on a tech ETF (QQQ).

Paper: Chen, C.-A. (2026), "Decoupling Take-Profit, Reset Rules, and
Reinvestment Anchors in Long-Horizon ETF Dollar-Cost Averaging", Zenodo.
doi:10.5281/zenodo.25409579

Rules (meta.json "rules"):
1. Decide each session at the close. Target weights apply at the next close.
   The only instrument is QQQ. The weight is 1 minus the cash fraction, and the
   cash fraction starts at 0.
2. Spike trigger: if QQQ's close is at least 10% above its 20-session simple
   moving average, the cash fraction is below 0.15, and at least 10 sessions
   have passed since the last trim, sell 10% of the current QQQ position. The
   cash fraction rises by 0.10 times the current weight, capped so total cash
   never exceeds 0.15.
3. Re-entry: if the cash fraction is above 0 and QQQ's close is at least 15%
   below its highest close of the previous 252 sessions (including today),
   reinvest all cash so the weight returns to 1.0.
4. Otherwise leave the weight unchanged (no change). Never sell the core
   position beyond these trims.
5. The weight is never negative and never above 1.0.

Implementation notes
* Strategies may keep no state, so the cash fraction is read from the engine:
  cash = 1 - ctx.holdings["QQQ"]. This is the actual cash fraction at the
  close of t, including drift since the last trade. With no QQQ position (the
  first decisions, before the initial buy has executed) the strategy targets
  weight 1.0 (cash fraction 0).
* The date of the last trim cannot be stored, so it is reconstructed from the
  price window: walking forward through the window, a past session counts as a
  trim when the spike condition held and no earlier counted trim lies within
  the previous 9 sessions. The cash-cap condition on past sessions is not
  known, so it is assumed to have allowed the trim; a spike day on which the
  real strategy was blocked only by the cap may therefore delay the next trim
  by up to 9 sessions. The cooldown also stops a trim from being repeated on
  the session after the decision, while the first order is still waiting to
  execute.
* Both triggers are applied in the order of the rules: a trim first, then the
  re-entry check on the updated cash. If both fire on the same session, the
  re-entry wins and the target is 1.0.
* On a re-entry the target 1.0 may be sent again on the next session (the
  order is still pending, so cash still shows as positive); it is the same
  target and only rebalances the small drift.
* With fewer than 252 sessions in the window the re-entry check is skipped.
* Signals use daily closes only.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
SMA_WINDOW = 20
SPIKE_RATIO = 1.10
TRIM_FRACTION = 0.10
CASH_CAP = 0.15
COOLDOWN = 10
HIGH_WINDOW = 252
DRAWDOWN = 0.15


class Strategy(BaseStrategy):
    universe = [TICKER]
    rebalance = "D"
    lookback = 300

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        if TICKER not in ctx.holdings:
            return {TICKER: 1.0}

        close = prices[TICKER]
        weight = float(ctx.holdings[TICKER])
        cash = max(0.0, 1.0 - weight)
        today = float(close.iloc[-1])
        n = len(close) - 1

        spike = (close >= SPIKE_RATIO * close.rolling(SMA_WINDOW).mean()).to_numpy()

        last_trim = None
        for i in range(n):
            if spike[i] and (last_trim is None or i - last_trim >= COOLDOWN):
                last_trim = i
        cooldown_ok = last_trim is None or n - last_trim >= COOLDOWN

        changed = False
        if spike[n] and cash < CASH_CAP and cooldown_ok:
            cash = min(cash + TRIM_FRACTION * weight, CASH_CAP)
            changed = True

        if cash > 0.0 and len(close) >= HIGH_WINDOW:
            high = float(close.iloc[-HIGH_WINDOW:].max())
            if today <= (1.0 - DRAWDOWN) * high:
                cash = 0.0
                changed = True

        if not changed:
            return None
        return {TICKER: float(min(max(1.0 - cash, 0.0), 1.0))}

"""Parabolic-spike gain trim with staged drawdown re-entry, applied to EWT.

Paper: Chen, Cheng-An (2026), "Decoupling Take-Profit, Reset Rules, and
Reinvestment Anchors in Long-Horizon ETF Dollar-Cost Averaging", Zenodo
(working paper). doi:10.5281/zenodo.25409579

Rules (meta.json "rules"):
1. Trade only EWT, long or cash. Keep a simulated savings account, rebuilt from
   the first available close (2015), with shares N, cash C and cost basis K, all
   starting at zero. On the first session on or after the 15th of each month,
   add 1 unit of new money and invest all of it in EWT at that close (N += 1/P,
   K += 1); cash from earlier sales is not touched by this contribution.
2. Each day at the close compute Bias = P / (simple average of the last 20
   closes, today included) - 1 and DD = P / (highest close of the last 252
   sessions, today included) - 1. Make no sale before 20 closes exist; while
   fewer than 252 closes exist, DD uses all of them (our choice). Process each
   day in this order: contribution, ladder reset, sale, buy-back.
3. The sale ladder has three tiers, each able to fire once until reset. Whenever
   Bias <= 0 or DD <= -8%, mark all three tiers as not fired.
4. Sale tiers are Bias >= +10%, +18% and +28%, and they sell 10%, 20% and 30%
   respectively of the unrealised gain G = max(0, N*P - K). When a sale is
   allowed, use the highest tier reached that has not fired, and mark it and the
   tiers below it as fired; at most one sale per day (our choice).
5. The sale amount is S = min(tier fraction * G, 0.15*(N*P + C) - C), so a sale
   never lifts cash above 15% of account value. If S > 0: reduce N by S/P,
   multiply K by (1 - S/(N*P)) using N before the sale, and add S to C
   (proportional cost-basis reduction is our choice). If S <= 0, do nothing: no
   tier is marked and no cooldown starts (our choice).
6. Sales and buy-backs each have their own 21-session cooldown: a sale needs at
   least 21 sessions since the previous sale, and a buy-back at least 21 sessions
   since the previous buy-back. Also allow at most one sale and one buy-back per
   calendar month (the monthly limit is our choice).
7. Buy-back: if there was no sale today (our choice), C > 0, DD <= -15% and the
   cooldown and monthly limit allow it, invest a fraction of the remaining cash:
   25% if DD > -25%, 40% if -35% < DD <= -25%, 60% if DD <= -35% (the deepest
   tier reached sets the fraction). With B the amount invested: N += B/P, C -= B,
   K += B. Buy-backs repeat after each cooldown for as long as the drawdown
   condition holds.
8. Target weight of EWT = N*P / (N*P + C), with the rest in cash. While the
   account is still empty (before the first contribution, N = 0 and C = 0), the
   target is 1, fully invested (our choice). Send a new target on the first
   decision of the backtest, on the day of the account's first contribution, and
   on days when the simulated account sold, bought back, or added a contribution
   while holding cash; otherwise return no change.

Implementation notes
* The class is expanding, so every call replays the simulated account from the
  first close up to the decision date. No state is kept between calls.
* Cooldowns are counted in rows of the price history: a trade is allowed when
  current index - last trade index >= 21.
* "C > 0" uses a small tolerance against floating-point residue.
* The simulated account ignores trading costs and interest on cash.
* The first decision of the backtest is recognised by having no holdings.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "EWT"
CONTRIBUTION_DAY = 15
CONTRIBUTION = 1.0
SMA_DAYS = 20
HIGH_DAYS = 252
RESET_DD = -0.08
SALE_BIAS = (0.10, 0.18, 0.28)
SALE_FRACTION = (0.10, 0.20, 0.30)
MAX_CASH_SHARE = 0.15
COOLDOWN = 21
BUY_DD = -0.15
BUY_DD_MIDDLE = -0.25
BUY_DD_DEEP = -0.35
BUY_FRACTION = (0.25, 0.40, 0.60)
CASH_TOL = 1e-9


class Strategy(BaseStrategy):
    universe = ["EWT"]
    rebalance = "D"
    lookback = 252
    expanding = True

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        close = prices[TICKER].dropna()
        if close.empty:
            return None

        bias = (close / close.rolling(SMA_DAYS).mean() - 1.0).tolist()
        drawdown = (close / close.rolling(HIGH_DAYS, min_periods=1).max() - 1.0).tolist()
        price = close.tolist()
        day = close.index.day.tolist()
        month = (close.index.year * 12 + close.index.month).tolist()
        today = len(price) - 1

        shares = 0.0
        cash = 0.0
        basis = 0.0
        fired = 0  # number of sale tiers (from the lowest) that have fired
        contribution_month = None
        sale_index = None
        sale_month = None
        buy_index = None
        buy_month = None
        contribution_event = False

        for i, p in enumerate(price):
            # 1. Monthly contribution.
            if day[i] >= CONTRIBUTION_DAY and month[i] != contribution_month:
                first = contribution_month is None
                contribution_month = month[i]
                shares += CONTRIBUTION / p
                basis += CONTRIBUTION
                if i == today:
                    contribution_event = first or cash > CASH_TOL

            # 2. Ladder reset (Bias is NaN, so never <= 0, before 20 closes).
            if bias[i] <= 0.0 or drawdown[i] <= RESET_DD:
                fired = 0

            # 3. Sale (NaN Bias reaches no tier).
            sold = False
            level = sum(bias[i] >= threshold for threshold in SALE_BIAS)
            if (level > fired
                    and (sale_index is None or i - sale_index >= COOLDOWN)
                    and month[i] != sale_month):
                value = shares * p
                gain = max(0.0, value - basis)
                amount = min(SALE_FRACTION[level - 1] * gain,
                             MAX_CASH_SHARE * (value + cash) - cash)
                if amount > 0.0:
                    basis *= 1.0 - amount / value
                    shares -= amount / p
                    cash += amount
                    fired = level
                    sale_index = i
                    sale_month = month[i]
                    sold = True

            # 4. Buy-back.
            if (not sold
                    and cash > CASH_TOL
                    and drawdown[i] <= BUY_DD
                    and (buy_index is None or i - buy_index >= COOLDOWN)
                    and month[i] != buy_month):
                if drawdown[i] > BUY_DD_MIDDLE:
                    fraction = BUY_FRACTION[0]
                elif drawdown[i] > BUY_DD_DEEP:
                    fraction = BUY_FRACTION[1]
                else:
                    fraction = BUY_FRACTION[2]
                invest = fraction * cash
                shares += invest / p
                cash -= invest
                basis += invest
                buy_index = i
                buy_month = month[i]

        send = (not ctx.holdings
                or contribution_event
                or sale_index == today
                or buy_index == today)
        if not send:
            return None

        value = shares * price[today]
        total = value + cash
        target = value / total if total > 0.0 else 1.0
        return {TICKER: float(target)}

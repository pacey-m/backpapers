"""Spike trim and drawdown re-entry on Bitcoin and Ether.

Paper: Chen, C.-A. (2026), "Decoupling Take-Profit, Reset Rules, and
Reinvestment Anchors in Long-Horizon ETF Dollar-Cost Averaging", Zenodo.
doi:10.5281/zenodo.25409579

Rules (meta.json "rules"):
1. Trade BTC-USD and ETH-USD daily on the crypto calendar. Each coin has a 50%
   sleeve of NAV (our choice) with its own virtual dollar-cost-averaging account,
   holding units, cash C and a moving-average cost basis K. All signals and
   virtual trades use that coin's daily close. The strategy is long only and
   expected to be almost always invested, with cash normally about 15% of a
   sleeve or less.
2. On each decision date, rebuild each account from nothing by replaying, day by
   day, the last 448 days up to and including that date (our choice). Use only
   days that have at least 252 closes of that coin up to and including them, so
   the replay is shorter when history is short. A coin with no such day has
   weight 0.
3. Monthly investment: on the 15th calendar day of each month, and also on the
   first replayed day (our choice), add 1 unit of money and buy the coin with it
   at that close. Units increase by 1/price and K increases by 1. Existing cash C
   is not touched.
4. Indicators on each replayed day: Bias = close / simple average of the last 20
   closes (including that day) - 1. DD = close / highest of the last 252 closes
   (including that day) - 1.
5. Reset of the sell ladder: all three sell tiers start unused. Before checking
   for a sale, mark all three unused again if Bias <= 0 or DD <= -8%.
6. Sale tiers: Bias >= +10% sells 10% of the unrealized gain, Bias >= +18% sells
   20%, and Bias >= +28% sells 30%. The unrealized gain is G = max(0, E - K),
   where E is units times close. Take the highest unused tier that Bias has
   reached, and after a sale mark it and all lower tiers as used (our choice).
   Each tier sells at most once per advance.
7. Cash cap: the sale amount is min(tier fraction x G,
   max(0, 0.15 x (E + C) - C)), so a sale never lifts cash above 15% of the
   account. Proceeds go to C. Units fall by amount/price, and K is reduced by the
   same proportion as the units (our choice). If the amount is zero, no sale
   occurs and no tier is marked.
8. Re-entry: if C > 0 and DD <= -15%, spend a share of the remaining cash on the
   coin: 25% if DD > -25%, 40% if -35% < DD <= -25%, and 60% if DD <= -35%. Use
   only the deepest tier reached (our choice). Units increase by amount/price, K
   increases by the amount and C falls by it. Buying can repeat while the
   condition holds, subject to the limits in the next rule.
9. Trade limits: a sale needs at least 21 days since the previous sale, and a
   buy-back at least 21 days since the previous buy-back. There is also at most
   one sale and one buy-back per calendar month (our choice). Monthly investments
   do not count.
10. Target weight of each coin = 0.5 x E / (E + C) at the end of the replay; the
    rest of the sleeve stays in cash. Send new target weights for both coins on
    the first decision, on the 15th of each month, and on any day when either
    account makes a sale or buy-back on the decision date itself. On all other
    days return 'no change' (our choice).

Implementation notes
* Both accounts are recomputed from the price window on every call; no state is
  kept between calls.
* lookback = 699 rows: 448 replayed days, the earliest of which has 252 closes.
* Within a replayed day the order is: monthly investment, indicators, ladder
  reset, sale, buy-back.
* A first replayed day that is also the 15th receives one investment, not two.
* The 21-day limit is current row index minus last trade row index >= 21.
* The first decision is recognised by having no open positions while a target
  weight is positive.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

SLEEVE = 0.5
REPLAY_DAYS = 448
HIGH_DAYS = 252
AVERAGE_DAYS = 20
INVEST_DAY = 15
CONTRIBUTION = 1.0
RESET_BIAS = 0.0
RESET_DD = -0.08
# (Bias threshold, fraction of the unrealized gain sold), lowest tier first.
SELL_TIERS = ((0.10, 0.10), (0.18, 0.20), (0.28, 0.30))
CASH_CAP = 0.15
BUY_TRIGGER_DD = -0.15
# (drawdown, share of cash spent), deepest tier first; otherwise BUY_SHARE_SHALLOW.
BUY_TIERS_DEEP = ((-0.35, 0.60), (-0.25, 0.40))
BUY_SHARE_SHALLOW = 0.25
COOLDOWN_DAYS = 21


def replay(close: pd.Series) -> tuple[float, bool]:
    """Rebuild one virtual account.

    Returns the invested share E / (E + C) at the end of the replay, and whether
    a sale or buy-back happened on the last row (the decision date).
    """
    count = len(close)
    if count < HIGH_DAYS:
        return 0.0, False

    values = close.to_numpy(dtype=float)
    bias = (close / close.rolling(AVERAGE_DAYS).mean() - 1.0).to_numpy()
    drawdown = (close / close.rolling(HIGH_DAYS).max() - 1.0).to_numpy()
    day_of_month = close.index.day.to_numpy()
    month_id = (close.index.year * 12 + close.index.month).to_numpy()

    first = max(HIGH_DAYS - 1, count - REPLAY_DAYS)
    units = 0.0
    cash = 0.0
    basis = 0.0
    used = [False] * len(SELL_TIERS)
    last_sale: int | None = None
    last_buy: int | None = None
    traded_last_row = False

    for i in range(first, count):
        price = float(values[i])

        if i == first or day_of_month[i] == INVEST_DAY:
            units += CONTRIBUTION / price
            basis += CONTRIBUTION

        if bias[i] <= RESET_BIAS or drawdown[i] <= RESET_DD:
            used = [False] * len(SELL_TIERS)

        sale_allowed = last_sale is None or (
            i - last_sale >= COOLDOWN_DAYS and month_id[i] != month_id[last_sale]
        )
        if sale_allowed:
            for tier in range(len(SELL_TIERS) - 1, -1, -1):
                threshold, fraction = SELL_TIERS[tier]
                if used[tier] or not bias[i] >= threshold:
                    continue
                equity = units * price
                gain = max(0.0, equity - basis)
                room = max(0.0, CASH_CAP * (equity + cash) - cash)
                amount = min(fraction * gain, room)
                if amount > 0.0:
                    sold = amount / price
                    basis *= 1.0 - sold / units
                    units -= sold
                    cash += amount
                    used[: tier + 1] = [True] * (tier + 1)
                    last_sale = i
                    traded_last_row = traded_last_row or i == count - 1
                break

        buy_allowed = last_buy is None or (
            i - last_buy >= COOLDOWN_DAYS and month_id[i] != month_id[last_buy]
        )
        if buy_allowed and cash > 0.0 and drawdown[i] <= BUY_TRIGGER_DD:
            share = BUY_SHARE_SHALLOW
            for level, deep_share in BUY_TIERS_DEEP:
                if drawdown[i] <= level:
                    share = deep_share
                    break
            amount = share * cash
            units += amount / price
            basis += amount
            cash -= amount
            last_buy = i
            traded_last_row = traded_last_row or i == count - 1

    equity = units * float(values[-1])
    return equity / (equity + cash), traded_last_row


class Strategy(BaseStrategy):
    universe = ["BTC-USD", "ETH-USD"]
    rebalance = "D"
    lookback = HIGH_DAYS + REPLAY_DAYS - 1

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        targets: dict[str, float] = {}
        traded = False
        for ticker in self.universe:
            invested, traded_on_date = replay(prices[ticker].dropna())
            targets[ticker] = float(SLEEVE * invested)
            traded = traded or traded_on_date

        first_decision = not ctx.holdings and any(w > 0.0 for w in targets.values())
        if first_decision or ctx.date.day == INVEST_DAY or traded:
            return targets
        return None

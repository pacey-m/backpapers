"""Annual winner-minus-loser quintile momentum (12-month formation, 12-month holding).

Paper: Aslan, S. and Sezgin Alp, O. (2026), "Borsa İstanbul Hisse Senedi
Piyasasında Momentum ve Zıtlık Stratejilerinin Kriz Dönemlerinde İncelenmesi",
Journal of Business Research - Turk 18(4), 3009-3025.
doi:10.20491/isarder.2026.2331

Rules (meta.json "rules"):
1. Universe: on the formation date, take every S&P 500 member on that date that
   has a valid adjusted close at each of the last 13 month-ends.
2. Portfolios are formed once a year, at the close of the last session of
   December, from the calendar year just ended (12-month formation period). At
   all other month-ends, make no change. If no positions are held yet (start of
   the backtest), form at once using the window that ended at the most recent
   December month-end (our choice).
3. For each stock, compute the 12 monthly simple returns of the formation year
   from month-end closes, subtract the market's return in each month, and add up
   the 12 differences. This is the cumulative abnormal return; no month is
   skipped. The market return is the same for all stocks, so ranking on the sum
   of the 12 raw monthly returns gives the identical order.
4. Rank the stocks from highest to lowest cumulative abnormal return. Winners are
   the top 20% and losers are the bottom 20%, each with floor(0.2 x N) stocks
   (the rounding is our choice).
5. Momentum position: go long the winners in equal weights totalling +100% of NAV
   and short the losers in equal weights totalling -100% of NAV (the size of each
   leg is our choice). The remaining capital stays in cash.
6. Hold the positions for the 12-month test period, until the next December
   formation, without resetting the weights in between (buy-and-hold within the
   year is our choice).

Implementation notes
* A month-end close is the close on the last session of the calendar month. A
  stock missing that session's price is not filled from an earlier day. The
  formation window is the 13 month-ends from December of year Y-1 to December of
  year Y.
* The market return is not subtracted (rule 3): each stock is scored by the sum
  of its 12 monthly simple returns.
* Ties in the score are ordered by ticker name.
* A call with no positions outside the December month-end uses the previous
  December's window, restricted to the current date's members. If the price
  history does not reach back over that whole window, nothing is traded and the
  portfolio is formed at a later call.
* "No change" is returned as None, so weights drift with prices. The engine
  itself sells stocks that leave the index or are delisted during the year.
* Each leg's total is 1.0 less a 1e-12 margin, only so that floating-point
  rounding cannot push gross exposure above 2.0.
* lookback = 490 sessions covers the longest case (December of year Y-2 through
  November of year Y).
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION_MONTHS = 12
QUANTILES = 5            # quintiles: each leg holds floor(N / 5) stocks
LEG_GROSS = 1.0 - 1e-12  # 100% of NAV per leg (margin for float rounding)


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "M"
    lookback = 490

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        is_formation = ctx.is_month_end and ctx.date.month == 12
        if not is_formation and ctx.holdings:
            return None

        # The December that closes the formation year.
        year = ctx.date.year if is_formation else ctx.date.year - 1
        wanted = pd.period_range(
            start=f"{year - 1}-12", periods=FORMATION_MONTHS + 1, freq="M"
        )

        months = prices.index.to_period("M")
        last_session = ~months.duplicated(keep="last")
        month_end = prices.loc[last_session]
        month_end.index = months[last_session]
        if not wanted.isin(month_end.index).all():
            return None

        window = month_end.loc[wanted].dropna(axis=1)
        monthly = (window / window.shift(1) - 1.0).iloc[1:]
        scores = monthly.sum(axis=0)

        count = len(scores) // QUANTILES
        if count == 0:
            return None

        ranked = scores.sort_index().sort_values(ascending=False, kind="stable")
        weight = LEG_GROSS / count
        target = {ticker: float(weight) for ticker in ranked.index[:count]}
        target.update({ticker: float(-weight) for ticker in ranked.index[-count:]})
        return target

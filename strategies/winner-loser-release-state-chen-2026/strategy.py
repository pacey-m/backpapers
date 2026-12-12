"""Earnings-season winner/loser state: momentum after underreaction, value after overreaction.

Paper: Chen, X., Su, D. and Zhang, J. (2026), "Moments of Truth: The
Identification of Underreaction and Overreaction, and Anomalies", SSRN Working
Paper. doi:10.2139/ssrn.7770158

Rules (meta.json "rules"):
1. Release months are January, April, July and October, the months in which US
   quarterly earnings announcements cluster. The state is evaluated on the last
   session of each release month.
2. Let F be the last session of the month before the release month (for example
   the last session of December for a January release month). Use the S&P 500
   members on the decision date that have valid prices at all dates needed below.
3. Formation return of each stock: the month-end close of the month before F
   divided by the month-end close 12 months before F, minus 1. This is the
   classic 12-1 momentum and skips the month ending at F.
4. Rank stocks on the formation return. Winners are the top decile and losers
   the bottom decile.
5. Release-month return of each stock: the close on the last session of the
   release month divided by the close at F, minus 1.
6. State spread: the equal-weighted average release-month return of the winners
   minus that of the losers.
7. If the state spread is above 0, the state is 'underreaction'; if it is 0 or
   below, the state is 'overreaction'. The state stays in force from this
   release month-end until the next release month-end, so it covers three
   monthly rebalances.
8. Momentum leg, used at every month-end while the state is underreaction:
   compute the 12-1 momentum of the current S&P 500 members. This is the
   month-end close one month ago divided by the month-end close 12 months ago,
   minus 1.
9. In that leg, go long the top decile in equal weights summing to +1.0 and
   short the bottom decile in equal weights summing to -1.0. IWD and IWF get
   weight 0.
10. Value leg, used at every month-end while the state is overreaction: weight
    +1.0 on IWD and -1.0 on IWF. All individual stocks get weight 0.
11. Gross exposure is 2.0 in both states. There is no cash allocation apart from
    what is implied by the dollar-neutral long-short positions.
12. Rebalance on the last session of every month. Trades fill at the next
    session's close.

Implementation notes
* Strategies keep no memory between calls, so the state is recomputed on every
  call from the most recent completed release month-end in the window (the
  current month counts only if the decision date is its last session).
* Because of that recomputation, the stocks used for the state are the S&P 500
  members on the current decision date (the columns of ``prices``), which may
  differ slightly from the members on the release month-end itself in the two
  months after it.
* Month-end closes are the close on the last session of each calendar month in
  the window (NaN kept, not filled). The decision date's close is the current
  month-end; on the engine's forced first decision (not a month-end) the latest
  close stands in for it.
* Decile size is floor(N/10), at least 1. Ties are broken by ticker (stable sort
  on alphabetically ordered tickers). Stocks with a NaN or non-positive price at
  any required date are dropped.
* If the window does not hold enough history to compute the state or the
  momentum signal, the strategy holds nothing.
* lookback = 360 sessions (about 17 months) covers the worst case: a state set
  two months ago, whose formation start lies 15 months before the decision.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

VALUE_ETF = "IWD"
GROWTH_ETF = "IWF"
RELEASE_MONTHS = (1, 4, 7, 10)
DECILE = 10


def _month_end_closes(prices: pd.DataFrame) -> pd.DataFrame:
    """Close on the last session of each calendar month, indexed by month period."""
    periods = prices.index.to_period("M")
    last_pos = pd.Series(np.arange(len(prices)), index=periods).groupby(level=0).last()
    me = prices.iloc[last_pos.to_numpy()]
    return me.set_axis(last_pos.index, axis=0)


def _deciles(signal: pd.Series) -> tuple[list[str], list[str]]:
    """Return (top decile, bottom decile) tickers, ties broken by ticker."""
    ordered = signal.sort_index().sort_values(kind="mergesort")
    n = max(len(ordered) // DECILE, 1)
    return list(ordered.index[-n:]), list(ordered.index[:n])


def _valid(*rows: pd.Series) -> pd.Index:
    frame = pd.concat(rows, axis=1)
    ok = frame.notna().all(axis=1) & (frame > 0).all(axis=1)
    return frame.index[ok]


class Strategy(BaseStrategy):
    universe = ["SP500", "IWD", "IWF"]
    rebalance = "M"
    lookback = 360

    def _state(self, me: pd.DataFrame, stocks: list[str], ctx: Context) -> bool | None:
        """True = underreaction, False = overreaction, None = not computable."""
        current = me.index[-1]
        candidates = [p for p in me.index if p.month in RELEASE_MONTHS
                      and (p < current or (p == current and ctx.is_month_end))]
        if not candidates:
            return None
        release = candidates[-1]
        f, form_end, form_start = release - 1, release - 2, release - 13
        if any(p not in me.index for p in (f, form_end, form_start)):
            return None
        sub = me[stocks]
        rows = [sub.loc[release], sub.loc[f], sub.loc[form_end], sub.loc[form_start]]
        names = _valid(*rows)
        if len(names) < 2:
            return None
        formation = sub.loc[form_end, names] / sub.loc[form_start, names] - 1.0
        release_ret = sub.loc[release, names] / sub.loc[f, names] - 1.0
        winners, losers = _deciles(formation)
        spread = float(release_ret[winners].mean() - release_ret[losers].mean())
        return spread > 0.0

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float]:
        stocks = [c for c in prices.columns if c not in (VALUE_ETF, GROWTH_ETF)]
        me = _month_end_closes(prices)
        state = self._state(me, stocks, ctx)
        if state is None:
            return {VALUE_ETF: 0.0, GROWTH_ETF: 0.0}

        if not state:
            return {VALUE_ETF: 1.0, GROWTH_ETF: -1.0}

        if len(me) < 13:
            return {VALUE_ETF: 0.0, GROWTH_ETF: 0.0}
        one_ago = me[stocks].iloc[-2]
        twelve_ago = me[stocks].iloc[-13]
        names = _valid(one_ago, twelve_ago)
        if len(names) < 2:
            return {VALUE_ETF: 0.0, GROWTH_ETF: 0.0}
        momentum = one_ago[names] / twelve_ago[names] - 1.0
        winners, losers = _deciles(momentum)
        out: dict[str, float] = {VALUE_ETF: 0.0, GROWTH_ETF: 0.0}
        for t in winners:
            out[str(t)] = 1.0 / len(winners)
        for t in losers:
            out[str(t)] = -1.0 / len(losers)
        return out

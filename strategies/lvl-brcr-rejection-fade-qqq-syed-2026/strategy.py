"""Key Daily Level Sweep-and-Reject Fade on QQQ (15-minute bars).

Paper: Syed, A. R. (2026), "Lvl BRCR: Breakout, Retest, Continuation and
Rejection at Key Daily Levels - An Original Intraday Strategy and Indicator:
Definition and Multi-Timeframe Evaluation on NAS100", Zenodo.
doi:10.5281/zenodo.24500635

Rules (meta.json "rules"):
1. Bars: QQQ 15-minute regular-hours bars (09:30-16:00 ET). The strategy decides
   at the close of each 15-minute bar, from 09:45 to 15:45, and at close-1
   (15:59). Orders fill one minute after the decision.
2. Key levels for the current day, computed from regular-hours daily bars of QQQ.
3. Daily levels: the high and low of each of the previous three sessions (PDH,
   PDL, D2H, D2L, D3H, D3L) and today's opening price (the 09:30 open).
4. Weekly gap levels: last week's final-session close and this week's
   first-session open. These two levels apply on every day of the current week.
5. This gives nine levels. Duplicate levels are merged when they lie within
   0.01% of each other.
6. Bearish rejection signal: at a bar close, some level L satisfies
   bar open < L, bar high > L and bar close < L.
7. Bullish rejection signal: the mirror case, with bar open > L, bar low < L and
   bar close > L.
8. The opening level counts only for bars after the first bar of the day.
9. Entry: if flat and exactly one direction is signalled (by any level), enter
   at the decision. Short QQQ at weight -1.0 on a bearish signal; long QQQ at
   +1.0 on a bullish signal. If both directions are signalled, do nothing.
10. No new entries at the 15:45 decision. At most one position at a time; after
    an exit, a new signal on a later bar may open a new trade.
11. Stop: for a short, the high of the signal bar; for a long, the low of the
    signal bar. At each subsequent 15-minute decision, if the just-completed
    bar's close is at or beyond the stop, close the whole remaining position.
12. Targets for a short: TP1-TP3 are the first three distinct key levels
    strictly below the entry price, nearest first.
13. Targets for a long: TP1-TP3 are the first three distinct key levels
    strictly above the entry price, nearest first.
14. Scaling out: three equal thirds. At each decision, if the completed bar's
    close has reached TPk, close one third for each target reached that has not
    yet been taken.
15. Missing targets: thirds without a target stay open until the stop or the
    end of the day.
16. Break-even: after TP1 is taken, the stop moves to the entry price, still
    checked on 15-minute closes.
17. End of day: at close-1 (15:59), close any open position. No overnight
    positions; idle capital sits in cash.

Implementation notes
* Daily OHLC is built from the 15-minute regular-hours bars (first open, max
  high, min low, last close of each session), so levels match the bars traded.
* Weeks are calendar weeks (Monday-based). "Last week's final-session close" is
  the close of the last session before this week's first session. Trading is
  skipped when the window lacks three full prior sessions or a prior week.
* Duplicate merging: levels are sorted and a level within 0.01% of the last
  kept one is dropped. On the first bar of the day the opening level is left
  out before merging (the first bar's open equals the session open, so a strict
  "open < L" / "open > L" test can never fire on that level anyway, including
  the weekly open on the week's first session).
* The strategy keeps no state: the open trade is rebuilt from ctx. The signal
  bar is the last bar ending at or before ctx.entry_date; every later bar of the
  day is replayed in order to know the current stop (signal-bar extreme, or the
  entry price after TP1) and how many thirds have been taken. Targets use
  ctx.entry_price (the fill price) and the day's merged key levels. A trade
  acts only on the just-completed bar; if the replay finds a stop hit on an
  earlier bar the remainder is closed. Several targets reached on one close are
  taken together. After partial exits the weight is set to +/-2/3 or +/-1/3.
* Stops and targets are close-based (15-minute closes), not intrabar.
* The close-1 decision is recognised by a minute that is not a multiple of 15;
  on early-close days it is the only late decision and flattens the book.
* lookback = 300 bars (about 11 sessions) always covers the previous week's
  last session and the three prior sessions with full data.
"""
from __future__ import annotations

import pandas as pd

from engine.interface import BaseStrategy, Context

TICKER = "QQQ"
MERGE_TOL = 0.0001          # 0.01%
N_PRIOR_DAYS = 3
N_TARGETS = 3
FULL_WEIGHT = 1.0

DECISION_TIMES = [f"{m // 60:02d}:{m % 60:02d}" for m in range(9 * 60 + 45, 15 * 60 + 46, 15)] + ["close-1"]


def _merge(levels: list[float]) -> list[float]:
    kept: list[float] = []
    for v in sorted(levels):
        if kept and abs(v - kept[-1]) <= MERGE_TOL * abs(kept[-1]):
            continue
        kept.append(v)
    return kept


class Strategy(BaseStrategy):
    universe = ["QQQ"]
    rebalance = "I"
    lookback = 300
    decision_times = DECISION_TIMES
    bar = "15Min"
    fields = ["open", "high", "low", "close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        held = float(ctx.holdings.get(TICKER, 0.0))
        t = ctx.time
        if t is None:
            return None
        if t.minute % 15 != 0:  # close-1: flat into the close
            return {TICKER: 0.0} if held != 0.0 else None

        o = prices["open"][TICKER]
        h = prices["high"][TICKER]
        lo = prices["low"][TICKER]
        c = prices["close"][TICKER]
        day = prices.index.normalize()
        if len(prices) == 0 or prices.index[-1].date() != t.date():
            return None

        daily = pd.DataFrame({
            "open": o.groupby(day).first(),
            "high": h.groupby(day).max(),
            "low": lo.groupby(day).min(),
            "close": c.groupby(day).last(),
        })
        dates = daily.index
        if len(dates) < N_PRIOR_DAYS + 2:
            return None
        week = dates - pd.to_timedelta(dates.day_of_week, unit="D")
        first_in_week = dates[week == week[-1]][0]
        prior = dates[dates < first_in_week]
        if len(prior) == 0 or prior[-1] == dates[0]:
            return None

        prev = daily.iloc[-(N_PRIOR_DAYS + 1):-1]
        base = list(prev["high"]) + list(prev["low"]) + [
            float(daily["close"].loc[prior[-1]]),
            float(daily["open"].loc[first_in_week]),
        ]
        today_open = float(daily["open"].iloc[-1])
        all_levels = _merge(base + [today_open])

        today_mask = day == dates[-1]
        bo, bh, bl, bc = float(o.iloc[-1]), float(h.iloc[-1]), float(lo.iloc[-1]), float(c.iloc[-1])

        if held == 0.0:
            if t.hour == 15 and t.minute == 45:
                return None
            first_bar = int(today_mask.sum()) == 1
            levels = _merge(base) if first_bar else all_levels
            bear = any(bo < L < bh and bc < L for L in levels)
            bull = any(bo > L > bl and bc > L for L in levels)
            if bear and not bull:
                return {TICKER: -FULL_WEIGHT}
            if bull and not bear:
                return {TICKER: FULL_WEIGHT}
            return None

        # Open position: rebuild the trade state from the entry.
        side = 1.0 if held > 0 else -1.0
        entry_dt = ctx.entry_date.get(TICKER)
        entry_px = ctx.entry_price.get(TICKER)
        if entry_dt is None or entry_px is None or pd.Timestamp(entry_dt).date() != t.date():
            return {TICKER: 0.0}
        today_idx = prices.index[today_mask]
        sig_idx = today_idx[today_idx <= entry_dt]
        if len(sig_idx) == 0:
            return {TICKER: 0.0}
        sig = sig_idx[-1]
        stop = float(lo.loc[sig]) if side > 0 else float(h.loc[sig])
        entry_px = float(entry_px)
        if side > 0:
            targets = sorted(L for L in all_levels if L > entry_px)[:N_TARGETS]
        else:
            targets = sorted((L for L in all_levels if L < entry_px), reverse=True)[:N_TARGETS]

        after = today_idx[today_idx > entry_dt]
        taken = 0
        changed_now = False
        for i, ts in enumerate(after):
            close = float(c.loc[ts])
            if (side > 0 and close <= stop) or (side < 0 and close >= stop):
                return {TICKER: 0.0}
            reached = sum(1 for tp in targets if (close >= tp if side > 0 else close <= tp))
            new_taken = max(taken, reached)
            if new_taken > taken:
                stop = entry_px  # break-even once TP1 is taken
            changed_now = (i == len(after) - 1) and new_taken > taken
            taken = new_taken

        remaining = N_TARGETS - taken
        if remaining <= 0:
            return {TICKER: 0.0}
        if changed_now:
            return {TICKER: float(side * FULL_WEIGHT * remaining / N_TARGETS)}
        return None

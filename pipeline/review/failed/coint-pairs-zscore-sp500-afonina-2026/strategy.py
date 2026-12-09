"""Cointegrated stock pairs with z-score entry, exit and stop-loss (S&P 500).

Paper: Afonina, V. and Pilshchikov, Z. (2026), "Developing a Statistical
Arbitrage Trading Strategy Based On Cointegrated Stock Pairs", SSRN 7756859.
doi:10.2139/ssrn.7756859

Rules (meta.json "rules"):
1. Universe: the S&P 500 members on each formation date that have a complete
   daily price history over the previous 500 sessions. Work with log adjusted
   closes.
2. Formation dates: the first decision date that has 500 sessions of history,
   then every 126 sessions after that. Each formation date closes all open pair
   positions and starts a new 126-session trading period.
3. Pre-screen: over the 500-session formation window, normalise each stock's
   price to 1 on the first day. For every pair, compute the sum of squared
   differences between the two normalised series. Keep the 200 pairs with the
   smallest distance as candidates.
4. Engle-Granger step for each candidate (A, B), A being the stock with the
   lower ticker alphabetically: regress log(A) on a constant and log(B) over the
   window by OLS. This gives alpha and the hedge ratio beta. Require beta > 0.
   The spread is s = log(A) - alpha - beta*log(B).
5. Unit-root test: Dickey-Fuller regression with no lags,
   ds_t = c + b*s_{t-1} + e. Pass if the t-statistic of b is below -3.34.
6. Half-life filter: half-life = -ln(2)/b. Pass only if b < 0 and the
   half-life is between 2 and 60 sessions.
7. Selection: rank passing pairs by DF t-statistic, most negative first.
   Greedily take pairs sharing no stock with an already chosen pair, until 4
   are chosen. Fewer pass: trade those; none: cash until the next formation.
8. Frozen parameters: alpha, beta, the spread mean mu and standard deviation sd
   (formation window) stay fixed for the whole trading period.
9. Daily signal: z = (s_today - mu) / sd, from today's closes.
10. Entry: a flat pair with z > +2 goes short the spread (short A, long B); a
    flat pair with z < -2 goes long the spread (long A, short B).
11. Exit: close a position when |z| < 0.5.
12. Stop-loss: close a position when |z| > 3.5. After a stop, the pair may not
    re-enter until |z| has first come back below 2.
13. Sizing: each pair has gross 0.5 of NAV: leg A +-0.5/(1+beta), leg B the
    opposite sign with 0.5*beta/(1+beta). Four pairs: gross at most 2.
14. Forced exit: if either stock leaves the index or has no price, close that
    pair and do not trade it again for the rest of the trading period.
15. Between signals: on days with no entry, exit, stop or formation event,
    leave positions unchanged. Capital outside open pairs is cash.

Implementation notes
* Strategies may keep no state, so every call rebuilds the current trading
  period from ``prices``: it finds the latest formation date, re-runs the
  formation on the 500 sessions ending there, and replays the entry / exit /
  stop state machine for each selected pair from the formation date to today.
  This needs 500 + 125 rows, so lookback = 626 (the backtest starts once 626
  sessions of history exist, about mid-2018, which is itself a formation date).
* Formation schedule: the first date with 500 sessions of history in the index
  data (which starts 2016-01-04) is 2017-12-26; formation dates are every 126
  NYSE sessions after it. Sessions are counted with a rule-based NYSE holiday
  calendar (plus the 2018-12-05 and 2025-01-09 closures); an unscheduled
  future closure would shift later formation dates by one session.
* Membership approximation (rules 1 and 14): ``prices`` only has today's index
  members, so the re-run formation uses the stocks that are members today and
  have 500 complete sessions in the formation window. A stock that left the
  index during the period drops out (its pair is not traded again; the remaining
  leg is closed), and a stock that joined during the period can enter the
  candidate set. This differs from the formation-date membership only when the
  index changes during a trading period.
* A pair with a missing price on any day since formation is dead for the rest
  of the period (rule 14).
* Thresholds are levels on the daily close: a flat, unblocked pair enters
  whenever z > 2 (or < -2), including on the formation date itself; stops and
  exits are checked on closes only (close-based stop). Each day the open
  position is processed first (stop if |z| > 3.5, else exit if |z| < 0.5), then
  a flat pair may unblock (|z| < 2) or enter.
* sd is the sample standard deviation (ddof=1) of the formation-window spread.
  Distance ties are broken by ticker order; DF t-statistic ties likewise.
* Orders: on a formation date the full target is sent (everything else closed).
  On other dates an open pair whose two legs are already held with the right
  signs is kept (None, drifting); a pair that should be open but is not is set
  to its target weights; held stocks not in an open pair are closed. If nothing
  changes, ``None`` is returned.
* Engine limit safeguard (not in the rules): if new legs plus drifted kept
  positions would exceed the engine's 2.0 gross cap, the new legs are scaled
  down just enough to fit.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

FORMATION = 500
PERIOD = 126
N_CANDIDATES = 200
N_PAIRS = 4
DF_CRIT = -3.34
HL_MIN = 2.0
HL_MAX = 60.0
ENTRY_Z = 2.0
EXIT_Z = 0.5
STOP_Z = 3.5
PAIR_GROSS = 0.5
GROSS_CAP = 2.0 - 1e-9
ANCHOR = pd.Timestamp("2017-12-26")
SPECIAL_CLOSURES = ["2018-12-05", "2025-01-09"]


def _easter(year: int) -> pd.Timestamp:
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return pd.Timestamp(year, month, day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year, month, 1)
    offset = (weekday - first.day_of_week) % 7
    return first + pd.Timedelta(days=offset + 7 * (n - 1))


def _observed(day: pd.Timestamp) -> pd.Timestamp:
    if day.day_of_week == 5:
        return day - pd.Timedelta(days=1)
    if day.day_of_week == 6:
        return day + pd.Timedelta(days=1)
    return day


def _nyse_holidays(year: int) -> list[pd.Timestamp]:
    days = []
    new_year = pd.Timestamp(year, 1, 1)
    if new_year.day_of_week != 5:  # Saturday New Year: no Friday holiday
        days.append(_observed(new_year))
    days.append(_nth_weekday(year, 1, 0, 3))   # Martin Luther King Jr. Day
    days.append(_nth_weekday(year, 2, 0, 3))   # Washington's Birthday
    days.append(_easter(year) - pd.Timedelta(days=2))  # Good Friday
    may_end = pd.Timestamp(year, 5, 31)
    days.append(may_end - pd.Timedelta(days=int(may_end.day_of_week)))  # Memorial Day
    if year >= 2022:
        days.append(_observed(pd.Timestamp(year, 6, 19)))  # Juneteenth
    days.append(_observed(pd.Timestamp(year, 7, 4)))
    days.append(_nth_weekday(year, 9, 0, 1))   # Labor Day
    days.append(_nth_weekday(year, 11, 3, 4))  # Thanksgiving
    days.append(_observed(pd.Timestamp(year, 12, 25)))
    return days


def _sessions_since_anchor(date: pd.Timestamp) -> int:
    """NYSE sessions in (ANCHOR, date]; negative if date is before ANCHOR."""
    date = pd.Timestamp(date).normalize()
    if date < ANCHOR:
        return -1
    hols = [pd.Timestamp(d) for d in SPECIAL_CLOSURES]
    for y in range(ANCHOR.year, date.year + 1):
        hols.extend(_nyse_holidays(y))
    hol_arr = pd.DatetimeIndex(hols).values.astype("datetime64[D]")
    begin = (ANCHOR + pd.Timedelta(days=1)).to_datetime64().astype("datetime64[D]")
    end = (date + pd.Timedelta(days=1)).to_datetime64().astype("datetime64[D]")
    return int(np.busday_count(begin, end, holidays=hol_arr))


def _formation(window: pd.DataFrame) -> list[tuple[str, str, float, float, float, float]]:
    """Select up to N_PAIRS pairs: (A, B, alpha, beta, mu, sd)."""
    ok = (window.notna() & (window > 0)).all()
    cols = sorted(str(c) for c in window.columns[ok.to_numpy()])
    if len(cols) < 2:
        return []
    px = window[cols].to_numpy(dtype=float)
    norm = px / px[0]
    sq = (norm ** 2).sum(axis=0)
    dist = sq[:, None] + sq[None, :] - 2.0 * (norm.T @ norm)
    iu, ju = np.triu_indices(len(cols), k=1)
    d = dist[iu, ju]
    order = np.lexsort((ju, iu, d))[:N_CANDIDATES]
    ia, ib = iu[order], ju[order]

    logp = np.log(px)
    y, x = logp[:, ia], logp[:, ib]
    with np.errstate(divide="ignore", invalid="ignore"):
        xm = x - x.mean(axis=0)
        ym = y - y.mean(axis=0)
        beta = (xm * ym).sum(axis=0) / (xm ** 2).sum(axis=0)
        alpha = y.mean(axis=0) - beta * x.mean(axis=0)
        s = y - alpha - beta * x
        lag = s[:-1]
        ds = np.diff(s, axis=0)
        lm = lag - lag.mean(axis=0)
        sxx = (lm ** 2).sum(axis=0)
        b = (lm * (ds - ds.mean(axis=0))).sum(axis=0) / sxx
        c = ds.mean(axis=0) - b * lag.mean(axis=0)
        resid = ds - c - b * lag
        n = ds.shape[0]
        se = np.sqrt((resid ** 2).sum(axis=0) / (n - 2) / sxx)
        tstat = b / se
        half_life = np.where(b < 0, -math.log(2.0) / b, np.inf)
        mu = s.mean(axis=0)
        sd = s.std(axis=0, ddof=1)

    passed = (
        np.isfinite(beta) & np.isfinite(alpha) & np.isfinite(tstat)
        & np.isfinite(mu) & np.isfinite(sd) & (sd > 0)
        & (beta > 0) & (tstat < DF_CRIT) & (b < 0)
        & (half_life >= HL_MIN) & (half_life <= HL_MAX)
    )
    idx = np.flatnonzero(passed)
    idx = idx[np.lexsort((ib[idx], ia[idx], tstat[idx]))]

    chosen: list[tuple[str, str, float, float, float, float]] = []
    used: set[str] = set()
    for k in idx:
        a_t, b_t = cols[ia[k]], cols[ib[k]]
        if a_t in used or b_t in used:
            continue
        chosen.append((a_t, b_t, float(alpha[k]), float(beta[k]), float(mu[k]), float(sd[k])))
        used.update((a_t, b_t))
        if len(chosen) == N_PAIRS:
            break
    return chosen


def _replay(seg: pd.DataFrame, pair: tuple[str, str, float, float, float, float]) -> int:
    """Spread position at the last row: +1 long, -1 short, 0 flat (or dead)."""
    a_t, b_t, alpha, beta, mu, sd = pair
    pa = seg[a_t].to_numpy(dtype=float)
    pb = seg[b_t].to_numpy(dtype=float)
    pos, blocked = 0, False
    for va, vb in zip(pa, pb):
        if not (va > 0 and vb > 0):  # no price: pair is dead for the period
            return 0
        z = (math.log(va) - alpha - beta * math.log(vb) - mu) / sd
        if pos != 0:
            if abs(z) > STOP_Z:
                pos, blocked = 0, True
            elif abs(z) < EXIT_Z:
                pos = 0
        elif blocked:
            if abs(z) < ENTRY_Z:
                blocked = False
        elif z > ENTRY_Z:
            pos = -1
        elif z < -ENTRY_Z:
            pos = 1
    return pos


class Strategy(BaseStrategy):
    universe = ["SP500"]
    rebalance = "D"
    lookback = FORMATION + PERIOD

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        count = _sessions_since_anchor(ctx.date)
        if count < 0:
            return {}
        phase = count % PERIOD
        f = len(prices) - 1 - phase
        if f < FORMATION - 1:
            return {}
        pairs = _formation(prices.iloc[f - FORMATION + 1:f + 1])
        seg = prices.iloc[f:]

        targets: list[tuple[str, float, str, float]] = []
        for pair in pairs:
            pos = _replay(seg, pair)
            if pos != 0:
                beta = pair[3]
                w_a = pos * PAIR_GROSS / (1.0 + beta)
                w_b = -pos * PAIR_GROSS * beta / (1.0 + beta)
                targets.append((pair[0], w_a, pair[1], w_b))

        if phase == 0:  # formation date: close everything, open the new targets
            out: dict[str, float | None] = {}
            for a_t, w_a, b_t, w_b in targets:
                out[a_t], out[b_t] = w_a, w_b
            return self._cap(out, {})

        held = {
            str(t): float(w) for t, w in ctx.holdings.items()
            if t in prices.columns and w is not None and float(w) != 0.0
        }
        out = {}
        changed = False
        for a_t, w_a, b_t, w_b in targets:
            h_a, h_b = held.get(a_t, 0.0), held.get(b_t, 0.0)
            if np.sign(h_a) == np.sign(w_a) and np.sign(h_b) == np.sign(w_b):
                out[a_t], out[b_t] = None, None
            else:
                out[a_t], out[b_t] = w_a, w_b
                changed = True
        for t in held:
            if t not in out:
                out[t] = 0.0
                changed = True
        if not changed:
            return None
        return self._cap(out, held)

    @staticmethod
    def _cap(out: dict[str, float | None], held: dict[str, float]) -> dict[str, float | None]:
        """Keep gross (kept positions included) within the engine's limit."""
        kept = sum(abs(held.get(t, 0.0)) for t, w in out.items() if w is None)
        new = sum(abs(w) for w in out.values() if w is not None)
        scale = 1.0
        if new > 0 and kept + new > GROSS_CAP:
            scale = max(GROSS_CAP - kept, 0.0) / new
        return {t: (None if w is None else float(w * scale)) for t, w in out.items()}

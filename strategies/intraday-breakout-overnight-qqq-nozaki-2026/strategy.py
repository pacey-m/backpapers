"""Time-shared Nasdaq-100 intraday breakout and overnight trades (QQQ, SMH).

Paper: Nozaki, A. (2026), "Time-Sharing Intraday Momentum and Overnight
Anomalies on the Nasdaq-100: An Evaluation on Pre-2019 Data", Zenodo
(preprint). doi:10.5281/zenodo.25528851

Rules (meta.json "rules"; the date and knot tables are the constants below):
1.  One capital pool for QQQ and SMH. Calls every 5 minutes 10:00-15:55, plus
    09:31, close-1 and close. If QQQ is held as an RSI(2) or pre-holiday
    position at the start of a session, there is no intraday trade that day.
    Pre-FOMC and last-hour lots are sold at the open and do not block. O is the
    09:30 open, C the previous session's last minute close; daily close and
    volume are the last minute close and summed regular-hours volume.
2.  Noise area (QQQ): w = mean |price at this minute / session open - 1| over the
    preceding 14 sessions (at least 10). Upper = max(O, C)(1 + w), lower =
    min(O, C)(1 - w). VWAP = cumulative volume-weighted (H+L+C)/3 since 09:30.
    P = last completed minute close.
3.  Entry checks every 30 minutes 10:00-14:30 (15:00 and 15:30 are checks
    without entry). Long if P > upper and g = O/C - 1 >= -0.003; short if
    P < lower and |g| > 0.003. Re-entry allowed. s = +1 long, -1 short.
4.  sigma = sample std of the last 14 QQQ daily returns ending yesterday.
    L0 = min(2, 0.02 R / sigma); R = 0.5 on CPI or payroll release dates.
5.  T = 0.75 + 0.5 p, p = interpolated percentile of
    x = 10000 s (P/P30 - 1); T = 1 at 10:00 or without P30.
6.  D = 0.5 if yesterday's return <= -0.020. G = 1.5 if s(O - C) > 0 and
    s(first half-hour close - O) > 0.
7.  V from the rank of yesterday's 5-day / prior-60-day volume ratio among the
    last 252 (at least 100): 1.25 if >= 0.75, 0.50 if <= 0.25, else 1.
8.  L = min(2, 2 L0 T D G V); weight s L, fixed until exit or reversal.
9.  Hard stop at every 5-minute check: s(price/entry - 1) <= -0.003 on the
    instrument held. At a 30-minute check: stop first, then a new signal.
10. Scheduled checks: exit reference max(upper, VWAP) long, min(lower, VWAP)
    short. An eligible opposite signal reverses at once; a same-direction
    breakout keeps. An exit alone waits for the first later 5-minute check with
    s(QQQ now - QQQ 5 minutes ago) > 0; reassessed at the next scheduled check.
11. Other checks, not waiting: exit if QQQ is beyond the reference and
    s(P/entry - 1) - k >= 0.001; k = 2 fee(q,E)/(qE) + 0.02/E,
    q = floor(14800 L / E).
12. Close the intraday position at close-1. No entries at or after 15:00.
13. Vehicle: simulate the intraday rules on QQQ over the preceding 60 sessions;
    reprice the same trades in SMH (prices doubled before 2023-05-05) with
    q_S = floor(q round(E,3) / S). If the summed SMH minus QQQ net profit is
    positive, today's intraday position is held in SMH.
14. At close-1 take the first eligible swing: RSI(2) QQQ, pre-holiday QQQ,
    pre-FOMC SMH, last-hour SMH; otherwise close swings. An existing RSI
    position is assessed first; RSI <-> pre-holiday keeps size and entry.
15. RSI(2): 0.5/0.5 smoothing seeded with the first change; 200 closes needed.
    Buy if RSI < 10 and close > SMA200; keep while close <= SMA3. Weight
    min(2, 0.02/(h a)), a, b = 14 and 60 day return std, h = 2 if a/b >= 1.15;
    weight 1 if a is invalid.
16. At 09:31, except on a pre-holiday session, sell the RSI position if
    O <= C(1 - u), u = mean |close/open - 1| of 14 sessions; no RSI re-entry at
    that close. At the first close after purchase only, halve an original RSI
    position below 99% of its entry price.
17. Pre-holiday session: next trading date >= 2 days later, not an ordinary
    weekend. At the close before one, buy QQQ at 1 if close > SMA200; reassess
    at the next close.
18. If the next session is an FOMC statement date, buy SMH at 2; sell next open.
19. (Part of 18: the FOMC date list.)
20. If QQQ one minute before the bell / 60 minutes before the bell <= 0.995,
    buy SMH at 1; sell at the next open.

Implementation notes and readings of ambiguous points
* 1-minute bars. No state is kept between calls: the swing labels are replayed
  from a flat start at the first session in the window with 200 closes, and the
  day's intraday trades (entry price, exit wait) are replayed from today's bars.
* The live replay fills one minute after the decision, as the engine does. The
  60-session shadow simulation fills at the decision price.
* A scheduled check that continues a wait also applies the 5-minute turn test.
  A same-direction breakout cancels a wait, also at 15:00 and 15:30.
* A stop followed by a same-direction entry at the same check is sent as a
  resize; the replay uses the new entry price for later stops.
* In rule 11, P and entry are QQQ prices. If q < 1 there is no early exit.
* The RSI entry price is the close of the purchase session.
* At the "close" call any SMH held is an overnight lot and is sold at the next
  open. An SMH lot still held at 09:31 is sold then.
* Stops are tested on minute closes at the 5-minute checks only.
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

# Minutes of the day (US Eastern); grid column 0 is the bar ending 09:31.
FIRST_BAR = 571
BARS = 390
BELL = 960
EARLY_BELL = 780
EARLY_BELL_COL = EARLY_BELL - FIRST_BAR
TEN_COL = 600 - FIRST_BAR
SCHEDULED_COLS = tuple(range(TEN_COL, 930 - FIRST_BAR + 1, 30))
LAST_ENTRY_COL = 870 - FIRST_BAR
FILL_LAG = 1

SESSIONS_NEEDED = 376
LOOKBACK = SESSIONS_NEEDED * BARS
RECENT_ROWS = 17 * BARS

NOISE_DAYS = 14
NOISE_MIN = 10
GAP_LIMIT = 0.003
MAX_LEVERAGE = 2.0
RISK_TARGET = 0.02
SIGMA_DAYS = 14
STOP = 0.003
EARLY_EXIT_MARGIN = 0.001
ACCOUNT = 14800.0
SHADOW_DAYS = 60
SMH_SPLIT = (2023, 5, 5)
SMA_DAYS = 200
RSI_ENTRY = 10.0
FOMC_WEIGHT = 2.0
LAST_HOUR_WEIGHT = 1.0
LAST_HOUR_RATIO = 0.995

KNOTS = np.array([
    -261.1, -85.0, -66.6, -56.5, -49.9, -45.1, -41.2, -37.6, -34.9, -32.4,
    -29.9, -28.0, -26.4, -24.6, -23.2, -21.7, -20.3, -19.2, -18.1, -17.0,
    -16.0, -15.2, -14.3, -13.5, -12.6, -11.8, -11.0, -10.3, -9.7, -9.1,
    -8.5, -7.9, -7.2, -6.7, -6.2, -5.6, -5.1, -4.7, -4.2, -3.7,
    -3.3, -2.8, -2.3, -1.8, -1.4, -0.9, -0.5, 0.0, 0.4, 0.8,
    1.2, 1.6, 2.1, 2.5, 2.9, 3.3, 3.8, 4.2, 4.7, 5.2,
    5.6, 6.1, 6.6, 7.0, 7.5, 7.9, 8.4, 8.9, 9.4, 9.9,
    10.5, 11.1, 11.7, 12.4, 13.0, 13.6, 14.3, 14.9, 15.6, 16.4,
    17.1, 18.0, 18.7, 19.6, 20.7, 21.8, 23.0, 24.3, 25.6, 26.9,
    28.3, 30.2, 32.1, 34.7, 37.4, 40.9, 44.9, 50.5, 59.0, 77.2,
    495.2,
])
RANKS = np.arange(101) / 100.0

CPI_DATES = {
    2016: "01-20 02-19 03-16 04-14 05-17 06-16 07-15 08-16 09-16 10-18 11-17 12-15",
    2017: "01-18 02-15 03-15 04-14 05-12 06-14 07-14 08-11 09-14 10-13 11-15 12-13",
    2018: "01-12 02-14 03-13 04-11 05-10 06-12 07-12 08-10 09-13 10-11 11-14 12-12",
    2019: "01-11 02-13 03-12 04-10 05-10 06-12 07-11 08-13 09-12 10-10 11-13 12-11",
    2020: "01-14 02-13 03-11 04-10 05-12 06-10 07-14 08-12 09-11 10-13 11-12 12-10",
    2021: "01-13 02-10 03-10 04-13 05-12 06-10 07-13 08-11 09-14 10-13 11-10 12-10",
    2022: "01-12 02-10 03-10 04-12 05-11 06-10 07-13 08-10 09-13 10-13 11-10 12-13",
    2023: "01-12 02-14 03-14 04-12 05-10 06-13 07-12 08-10 09-13 10-12 11-14 12-12",
    2024: "01-11 02-13 03-12 04-10 05-15 06-12 07-11 08-14 09-11 10-10 11-13 12-11",
    2025: "01-15 02-12 03-12 04-10 05-13 06-11 07-15 08-12 09-11 10-24 12-18",
    2026: "01-13 02-13 03-11 04-10 05-12 06-10 07-14 08-12 09-11 10-14 11-10 12-10",
}
PAYROLL_DATES = {
    2016: "01-08 02-05 03-04 04-01 05-06 06-03 07-08 08-05 09-02 10-07 11-04 12-02",
    2017: "01-06 02-03 03-10 04-07 05-05 06-02 07-07 08-04 09-01 10-06 11-03 12-08",
    2018: "01-05 02-02 03-09 04-06 05-04 06-01 07-06 08-03 09-07 10-05 11-02 12-07",
    2019: "01-04 02-01 03-08 04-05 05-03 06-07 07-05 08-02 09-06 10-04 11-01 12-06",
    2020: "01-10 02-07 03-06 04-03 05-08 06-05 07-02 08-07 09-04 10-02 11-06 12-04",
    2021: "01-08 02-05 03-05 04-02 05-07 06-04 07-02 08-06 09-03 10-08 11-05 12-03",
    2022: "01-07 02-04 03-04 04-01 05-06 06-03 07-08 08-05 09-02 10-07 11-04 12-02",
    2023: "01-06 02-03 03-10 04-07 05-05 06-02 07-07 08-04 09-01 10-06 11-03 12-08",
    2024: "01-05 02-02 03-08 04-05 05-03 06-07 07-05 08-02 09-06 10-04 11-01 12-06",
    2025: "01-10 02-07 03-07 04-04 05-02 06-06 07-03 08-01 09-05 11-20 12-16",
    2026: "01-09 02-11 03-06 04-03 05-08 06-05 07-02 08-07 09-04 10-02 11-06 12-04",
}
FOMC_DATES = {
    2015: "01-28 03-18 04-29 06-17 07-29 09-17 10-28 12-16",
    2016: "01-27 03-16 04-27 06-15 07-27 09-21 11-02 12-14",
    2017: "02-01 03-15 05-03 06-14 07-26 09-20 11-01 12-13",
    2018: "01-31 03-21 05-02 06-13 08-01 09-26 11-08 12-19",
    2019: "01-30 03-20 05-01 06-19 07-31 09-18 10-30 12-11",
    2020: "01-29 04-29 06-10 07-29 09-16 11-05 12-16",
    2021: "01-27 03-17 04-28 06-16 07-28 09-22 11-03 12-15",
    2022: "01-26 03-16 05-04 06-15 07-27 09-21 11-02 12-14",
    2023: "02-01 03-22 05-03 06-14 07-26 09-20 11-01 12-13",
    2024: "01-31 03-20 05-01 06-12 07-31 09-18 11-07 12-18",
    2025: "01-29 03-19 05-07 06-18 07-30 09-17 10-29 12-10",
    2026: "01-28 03-18 04-29 06-17 07-29 09-16 10-28 12-09",
    2027: "01-27 03-17 04-28 06-09 07-28 09-15 10-27 12-08",
}


def _date_set(table: dict[int, str]) -> frozenset:
    return frozenset(
        (year, int(item[:2]), int(item[3:]))
        for year, text in table.items()
        for item in text.split()
    )


NEWS_DAYS = _date_set(CPI_DATES) | _date_set(PAYROLL_DATES)
FOMC_DAYS = _date_set(FOMC_DATES)


# ---------------------------------------------------------------- NYSE calendar

def _calendar_day(stamp: pd.Timestamp) -> pd.Timestamp:
    return pd.Timestamp(year=stamp.year, month=stamp.month, day=stamp.day)


def _key(day: pd.Timestamp) -> tuple[int, int, int]:
    return (day.year, day.month, day.day)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> pd.Timestamp:
    first = pd.Timestamp(year=year, month=month, day=1)
    day = 1 + (weekday - first.day_of_week) % 7 + 7 * (n - 1)
    return pd.Timestamp(year=year, month=month, day=day)


def _observed(year: int, month: int, day: int) -> pd.Timestamp:
    date = pd.Timestamp(year=year, month=month, day=day)
    if date.day_of_week == 5:
        return date - pd.Timedelta(days=1)
    if date.day_of_week == 6:
        return date + pd.Timedelta(days=1)
    return date


def _easter(year: int) -> pd.Timestamp:
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    g = (b - (b + 8) // 25 + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    el = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * el) // 451
    month, day = divmod(h + el - 7 * m + 114, 31)
    return pd.Timestamp(year=year, month=month, day=day + 1)


def _holidays(year: int) -> list[pd.Timestamp]:
    may_end = pd.Timestamp(year=year, month=5, day=31)
    days = [
        _nth_weekday(year, 1, 0, 3),
        _nth_weekday(year, 2, 0, 3),
        _easter(year) - pd.Timedelta(days=2),
        may_end - pd.Timedelta(days=may_end.day_of_week),
        _observed(year, 7, 4),
        _nth_weekday(year, 9, 0, 1),
        _nth_weekday(year, 11, 3, 4),
        _observed(year, 12, 25),
    ]
    new_year = pd.Timestamp(year=year, month=1, day=1)
    if new_year.day_of_week != 5:
        days.append(_observed(year, 1, 1))
    if year >= 2022:
        days.append(_observed(year, 6, 19))
    return days


HOLIDAYS = frozenset(
    _key(day) for year in range(2012, 2041) for day in _holidays(year)
) | {(2018, 12, 5), (2025, 1, 9)}


def _next_session(day: pd.Timestamp) -> pd.Timestamp:
    nxt = day + pd.Timedelta(days=1)
    while nxt.day_of_week >= 5 or _key(nxt) in HOLIDAYS:
        nxt = nxt + pd.Timedelta(days=1)
    return nxt


def _pre_holiday(day: pd.Timestamp) -> bool:
    gap = (_next_session(day) - day).days
    return gap >= 2 and not (day.day_of_week == 4 and gap == 3)


def _early_close(day: pd.Timestamp) -> bool:
    if (day.month, day.day) in ((7, 3), (12, 24)):
        return day.day_of_week < 4
    return day.month == 11 and day.day_of_week == 4 and 23 <= day.day <= 29


# ---------------------------------------------------------------- data grids

def _ffill(values: np.ndarray, bell_col: np.ndarray) -> np.ndarray:
    """Forward fill within each session, blank after the bell."""
    cols = np.where(np.isfinite(values), np.arange(BARS), 0)
    cols = np.maximum.accumulate(cols, axis=1)
    out = values[np.arange(len(values))[:, None], cols]
    out[np.arange(BARS) > bell_col[:, None]] = np.nan
    return out


def _load(prices: pd.DataFrame) -> dict:
    """Session-by-minute grids and daily series built from the minute bars."""
    index = prices.index
    minute = np.asarray(index.hour) * 60 + np.asarray(index.minute)
    new_day = np.r_[True, np.diff(minute) <= 0]
    session = np.cumsum(new_day) - 1
    first_rows = np.flatnonzero(new_day)
    skip = 1 if len(first_rows) > 1 else 0  # the oldest session may be cut
    session = session - skip
    col = minute - FIRST_BAR
    use = (session >= 0) & (col >= 0) & (col < BARS)
    n = int(session[-1]) + 1
    rows = np.arange(n)
    dates = [_calendar_day(t) for t in index[first_rows[skip:]]]

    def grid(field: str, ticker: str) -> np.ndarray:
        out = np.full((n, BARS), np.nan)
        out[session[use], col[use]] = prices[(field, ticker)].to_numpy(dtype=float)[use]
        return out

    first_open = grid("open", "QQQ")
    day_open = first_open[rows, np.isfinite(first_open).argmax(axis=1)]
    close = grid("close", "QQQ")
    last = BARS - 1 - np.isfinite(close)[:, ::-1].argmax(axis=1)
    bell_col = np.where(last > EARLY_BELL_COL, BARS - 1, EARLY_BELL_COL)
    bell_col[-1] = EARLY_BELL_COL if _early_close(dates[-1]) else BARS - 1
    qqq = _ffill(close, bell_col)
    smh = _ffill(grid("close", "SMH"), bell_col)

    volume = grid("volume", "QQQ")
    typical = (grid("high", "QQQ") + grid("low", "QQQ") + close) / 3.0
    cum_value = np.nancumsum(typical * volume, axis=1)
    cum_volume = np.nancumsum(volume, axis=1)
    vwap = np.divide(cum_value, cum_volume, out=np.full((n, BARS), np.nan), where=cum_volume > 0)

    close_d = qqq[rows, bell_col]
    volume_d = np.nansum(volume, axis=1)
    prev_close = np.r_[np.nan, close_d[:-1]]

    move = np.abs(qqq / day_open[:, None] - 1.0)
    total = np.vstack([np.zeros(BARS), np.cumsum(np.nan_to_num(move), axis=0)])
    count = np.vstack([np.zeros(BARS), np.cumsum(np.isfinite(move), axis=0)])
    low_row = np.maximum(rows - NOISE_DAYS, 0)
    n_obs = count[rows] - count[low_row]
    noise = np.where(
        n_obs >= NOISE_MIN, (total[rows] - total[low_row]) / np.maximum(n_obs, 1), np.nan
    )
    upper = np.maximum(day_open, prev_close)[:, None] * (1.0 + noise)
    lower = np.minimum(day_open, prev_close)[:, None] * (1.0 - noise)

    ratio = np.full(n, np.nan)
    if n > 60:
        j = np.arange(60, n)
        cum = np.r_[0.0, np.cumsum(volume_d)]
        ratio[j] = ((cum[j + 1] - cum[j - 4]) / 5.0) / ((cum[j] - cum[j - 60]) / 60.0)

    gain = np.full(n, np.nan)
    loss = np.full(n, np.nan)
    if n > 1:
        delta = pd.Series(np.diff(close_d))
        gain[1:] = delta.clip(lower=0.0).ewm(alpha=0.5, adjust=False).mean().to_numpy()
        loss[1:] = (-delta).clip(lower=0.0).ewm(alpha=0.5, adjust=False).mean().to_numpy()

    return {
        "n": n, "dates": dates, "bell": bell_col, "qqq": qqq, "smh": smh, "vwap": vwap,
        "upper": upper, "lower": lower, "day_open": day_open, "close_d": close_d,
        "gap": day_open / prev_close - 1.0, "ret": close_d / prev_close - 1.0,
        "ratio": ratio, "gain": gain, "loss": loss,
    }


# ---------------------------------------------------------------- intraday rules

def _signal(m: dict, d: int, col: int) -> int:
    price = m["qqq"][d, col]
    gap = m["gap"][d]
    if price > m["upper"][d, col] and gap >= -GAP_LIMIT:
        return 1
    if price < m["lower"][d, col] and abs(gap) > GAP_LIMIT:
        return -1
    return 0


def _volume_multiplier(h: dict, d: int) -> float:
    window = h["ratio"][max(d - 252, 0):d]
    window = window[np.isfinite(window)]
    latest = h["ratio"][d - 1]
    if not np.isfinite(latest) or len(window) < 100:
        return 1.0
    below = int((window < latest).sum())
    equal = int((window == latest).sum())
    rank = round((below + (equal + 1) / 2.0) / len(window), 4)
    if rank >= 0.75:
        return 1.25
    if rank <= 0.25:
        return 0.50
    return 1.0


def _size(h: dict, d: int, col: int, side: int) -> float | None:
    """Intraday exposure L for an entry at grid column ``col`` of session ``d``."""
    if d < SIGMA_DAYS + 1:
        return None
    returns = h["ret"][d - SIGMA_DAYS:d]
    if not np.all(np.isfinite(returns)):
        return None
    sigma = float(np.std(returns, ddof=1))
    if sigma <= 0.0:
        return None
    news = 0.5 if _key(h["dates"][d]) in NEWS_DAYS else 1.0
    base = min(MAX_LEVERAGE, RISK_TARGET * news / sigma)

    trend = 1.0
    if col - 30 >= 0:
        earlier = h["qqq"][d, col - 30]
        if np.isfinite(earlier):
            x = 10000.0 * side * (h["qqq"][d, col] / earlier - 1.0)
            trend = 0.75 + 0.50 * float(np.interp(x, KNOTS, RANKS))

    prior_loss = 0.5 if h["ret"][d - 1] <= -0.020 else 1.0
    day_open = h["day_open"][d]
    aligned = (
        side * (day_open - h["close_d"][d - 1]) > 0
        and side * (h["qqq"][d, TEN_COL] - day_open) > 0
    )
    alignment = 1.5 if aligned else 1.0
    level = base * 2.0 * trend * prior_loss * alignment * _volume_multiplier(h, d)
    return float(min(MAX_LEVERAGE, level))


def _fee(q: float, price: float) -> float:
    cap = 0.0055 * q * price
    return min(max(0.00539 * q, 1.08), cap) + min(max(0.0055 * q, 1.10), cap) + 0.006 * q


def _round_trip_cost(level: float, entry: float) -> float:
    q = math.floor(ACCOUNT * level / entry)
    if q < 1:
        return math.inf
    return 2.0 * _fee(q, entry) / (q * entry) + 0.02 / entry


def _step(m, d, col, pos, held_px, lag, size_at):
    """One 5-minute check.

    Returns ``pos`` itself to keep it, None to be flat, or a new position dict.
    """
    def fresh(side: int) -> dict:
        fill = min(col + lag, BARS - 1)
        return {
            "side": side, "col": col, "entry": held_px[d, fill],
            "qqq_entry": m["qqq"][d, fill], "waiting": False, "level": None,
        }

    can_enter = col in SCHEDULED_COLS and col <= LAST_ENTRY_COL
    if pos is None:
        side = _signal(m, d, col) if can_enter else 0
        return fresh(side) if side != 0 else None

    side = pos["side"]
    if side * (held_px[d, col] / pos["entry"] - 1.0) <= -STOP:
        again = _signal(m, d, col) if can_enter else 0
        return fresh(again) if again != 0 else None

    price = m["qqq"][d, col]
    if side > 0:
        reference = np.fmax(m["upper"][d, col], m["vwap"][d, col])
    else:
        reference = np.fmin(m["lower"][d, col], m["vwap"][d, col])
    adverse = side * (price - reference) < 0
    turned = side * (price - m["qqq"][d, col - 5]) > 0

    if col in SCHEDULED_COLS:
        signal = _signal(m, d, col)
        if can_enter and signal == -side:
            return fresh(signal)
        if signal == side or not adverse:
            pos["waiting"] = False
            return pos
        if pos["waiting"] and turned:
            return None
        pos["waiting"] = True
        return pos

    if pos["waiting"]:
        return None if turned else pos

    move = side * (price / pos["qqq_entry"] - 1.0)
    if adverse and move >= EARLY_EXIT_MARGIN:
        if pos["level"] is None:
            pos["level"] = size_at(pos["col"], side)
        if (pos["level"] is not None
                and move - _round_trip_cost(pos["level"], pos["qqq_entry"]) >= EARLY_EXIT_MARGIN):
            return None
    return pos


# ---------------------------------------------------------------- vehicle switch

def _shadow_trades(h: dict, j: int) -> list:
    """Intraday trades of session j on QQQ as (position, exit column)."""
    def size_at(col: int, side: int) -> float | None:
        return _size(h, j, col, side)

    flat_col = int(h["bell"][j]) - 1
    trades = []
    pos = None
    for col in range(TEN_COL, flat_col, 5):
        new = _step(h, j, col, pos, h["qqq"], 0, size_at)
        if new is not pos:
            if pos is not None:
                trades.append((pos, col))
            pos = new
    if pos is not None:
        trades.append((pos, flat_col))
    return trades


def _profit(side: int, q: int, entry: float, exit_price: float) -> float:
    return side * q * (exit_price - entry) - _fee(q, entry) - _fee(q, exit_price) - 0.02 * q


def _smh_did_better(h: dict, blocked: np.ndarray, d: int) -> bool:
    difference = 0.0
    for j in range(max(d - SHADOW_DAYS, 0), d):
        if blocked[j]:
            continue
        scale = 2.0 if _key(h["dates"][j]) < SMH_SPLIT else 1.0
        for pos, exit_col in _shadow_trades(h, j):
            col, side = pos["col"], pos["side"]
            level = pos["level"] if pos["level"] is not None else _size(h, j, col, side)
            entry, exit_price = float(h["qqq"][j, col]), float(h["qqq"][j, exit_col])
            smh_entry = float(h["smh"][j, col]) * scale
            smh_exit = float(h["smh"][j, exit_col]) * scale
            if level is None or not np.all(np.isfinite([entry, exit_price, smh_entry, smh_exit])):
                continue
            q = math.floor(ACCOUNT * level / entry)
            smh_entry = round(smh_entry, 4)
            q_smh = math.floor(q * round(entry, 3) / smh_entry)
            difference += (
                _profit(side, q_smh, smh_entry, smh_exit) - _profit(side, q, entry, exit_price)
            )
    return difference > 0.0


# ---------------------------------------------------------------- swing rules

def _sma200(h: dict, d: int, price: float) -> float:
    return (float(np.sum(h["close_d"][d - SMA_DAYS + 1:d])) + price) / SMA_DAYS


def _rsi_buy(h: dict, d: int, price: float) -> bool:
    change = price - h["close_d"][d - 1]
    gain = 0.5 * max(change, 0.0) + 0.5 * h["gain"][d - 1]
    loss = 0.5 * max(-change, 0.0) + 0.5 * h["loss"][d - 1]
    rsi = 50.0 if gain + loss == 0.0 else 100.0 * gain / (gain + loss)
    return bool(rsi < RSI_ENTRY and price > _sma200(h, d, price))


def _rsi_weight(h: dict, d: int, price: float) -> float:
    returns = np.r_[h["ret"][d - 59:d], price / h["close_d"][d - 1] - 1.0]
    a = float(np.std(returns[-14:], ddof=1))
    b = float(np.std(returns, ddof=1))
    if not math.isfinite(a) or a <= 0.0:
        return 1.0
    scale = 2.0 if b > 0.0 and a / b >= 1.15 else 1.0
    return min(MAX_LEVERAGE, RISK_TARGET / (scale * a))


def _morning(h: dict, d: int, state: dict | None) -> tuple[dict | None, bool]:
    """The 09:31 RSI gap stop: (state after it, whether it fired)."""
    if state is None or state["label"] != "rsi" or _pre_holiday(h["dates"][d]):
        return state, False
    u = float(np.mean(np.abs(h["close_d"][d - 14:d] / h["day_open"][d - 14:d] - 1.0)))
    if h["day_open"][d] <= h["close_d"][d - 1] * (1.0 - u):
        return None, True
    return state, False


def _close_choice(h: dict, d: int, price: float, state: dict | None, stopped: bool) -> dict | None:
    """The QQQ swing position after the close-1 decision of session d."""
    rsi_allowed = not stopped
    if state is not None and state["label"] == "rsi":
        sma3 = (h["close_d"][d - 2] + h["close_d"][d - 1] + price) / 3.0
        if price <= sma3:
            if state["original"] and d == state["bought"] + 1 and price < 0.99 * state["entry"]:
                return {**state, "weight": 0.5 * state["weight"]}
            return state
        rsi_allowed = False

    if rsi_allowed and _rsi_buy(h, d, price):
        if state is not None:
            return {**state, "label": "rsi", "original": False}
        return {"label": "rsi", "weight": _rsi_weight(h, d, price),
                "entry": h["close_d"][d], "bought": d, "original": True}

    if _pre_holiday(_next_session(h["dates"][d])) and price > _sma200(h, d, price):
        if state is not None:
            return {**state, "label": "hol", "original": False}
        return {"label": "hol", "weight": 1.0,
                "entry": h["close_d"][d], "bought": d, "original": False}
    return None


def _swing(h: dict, d: int) -> tuple[np.ndarray, dict | None]:
    """Replay the swing rules up to the start of session d.

    Returns which sessions (up to d) started with a QQQ swing holding, and the
    holding at the start of session d.
    """
    blocked = np.zeros(d + 1, dtype=bool)
    state = None
    for j in range(SMA_DAYS - 1, d):
        blocked[j] = state is not None
        state, stopped = _morning(h, j, state)
        price = h["qqq"][j, h["bell"][j] - 1]
        state = _close_choice(h, j, price, state, stopped)
    blocked[d] = state is not None
    return blocked, state


# ---------------------------------------------------------------- decisions

def _orders(qqq: float | None = None, smh: float | None = None) -> dict[str, float | None] | None:
    if qqq is None and smh is None:
        return None
    return {"QQQ": qqq, "SMH": smh}


def _at_open(prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
    qqq_order = None
    smh_order = 0.0 if ctx.holdings.get("SMH", 0.0) != 0.0 else None
    if ctx.holdings.get("QQQ", 0.0) != 0.0:
        h = _load(prices)
        d = h["n"] - 1
        _, state = _swing(h, d)
        _, stopped = _morning(h, d, state)
        if stopped:
            qqq_order = 0.0
    return _orders(qqq_order, smh_order)


def _at_close_minus_1(prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
    h = _load(prices)
    d = h["n"] - 1
    bell_col = int(h["bell"][d])
    price = float(h["qqq"][d, bell_col - 1])
    _, start = _swing(h, d)
    state, stopped = _morning(h, d, start)
    new = _close_choice(h, d, price, state, stopped)

    held = ctx.holdings.get("QQQ", 0.0)
    qqq_order = None
    smh_target = 0.0
    if new is None:
        if held != 0.0:
            qqq_order = 0.0
        if _key(_next_session(h["dates"][d])) in FOMC_DAYS:
            smh_target = FOMC_WEIGHT
        elif price / h["qqq"][d, bell_col - 60] <= LAST_HOUR_RATIO:
            smh_target = LAST_HOUR_WEIGHT
    elif state is None or held == 0.0:
        qqq_order = float(new["weight"])
    elif new["weight"] < state["weight"]:
        qqq_order = 0.5 * float(held)

    smh_order = None
    if smh_target > 0.0 or ctx.holdings.get("SMH", 0.0) != 0.0:
        smh_order = smh_target
    return _orders(qqq_order, smh_order)


def _intraday(prices: pd.DataFrame, ctx: Context, col: int) -> dict[str, float | None] | None:
    held = [t for t, w in ctx.holdings.items() if w != 0.0]
    day = ctx.date.date()
    if any(ctx.entry_date[t].date() < day for t in held):
        return None  # a swing holding carried in: no intraday trading
    if not held and (col not in SCHEDULED_COLS or col > LAST_ENTRY_COL):
        return None

    recent = _load(prices.iloc[-RECENT_ROWS:])
    d = recent["n"] - 1
    memo: dict = {}

    def history() -> dict:
        if not memo:
            memo["h"] = _load(prices)
        return memo["h"]

    def size_at(entry_col: int, side: int) -> float | None:
        h = history()
        return _size(h, h["n"] - 1, entry_col, side)

    if not held:
        side = _signal(recent, d, col)
        if side == 0:
            return None
        h = history()
        today_row = h["n"] - 1
        blocked, _ = _swing(h, today_row)
        if blocked[today_row]:
            return None
        level = size_at(col, side)
        if level is None:
            return None
        if _smh_did_better(h, blocked, today_row):
            return _orders(smh=side * level)
        return _orders(qqq=side * level)

    vehicle = "SMH" if "SMH" in held else "QQQ"
    held_px = recent["smh"] if vehicle == "SMH" else recent["qqq"]
    pos = None
    for past in range(TEN_COL, col, 5):
        pos = _step(recent, d, past, pos, held_px, FILL_LAG, size_at)
    new = _step(recent, d, col, pos, held_px, FILL_LAG, size_at)

    if new is None:
        target = 0.0
    elif new is pos:
        return None
    else:
        level = size_at(col, new["side"])
        target = 0.0 if level is None else new["side"] * level
    if vehicle == "SMH":
        return _orders(smh=target)
    return _orders(qqq=target)


class Strategy(BaseStrategy):
    universe = ["QQQ", "SMH"]
    rebalance = "I"
    bar = "1Min"
    fields = ["open", "high", "low", "close", "volume"]
    lookback = LOOKBACK
    decision_times = (
        ["09:31"]
        + [f"{t // 60:02d}:{t % 60:02d}" for t in range(600, 956, 5)]
        + ["close-1", "close"]
    )

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        if ctx.is_close:
            # Any SMH still held is an overnight lot: sell it at the next open.
            return _orders(smh=0.0) if ctx.holdings.get("SMH", 0.0) != 0.0 else None

        day = _calendar_day(ctx.date)
        minute = ctx.time.hour * 60 + ctx.time.minute
        bell = EARLY_BELL if _early_close(day) else BELL
        if minute >= bell or prices.index[-1].date() != day.date():
            return None
        if minute == FIRST_BAR:
            return _at_open(prices, ctx)
        if minute == bell - 1:
            return _at_close_minus_1(prices, ctx)
        if minute < 600 or minute % 5 != 0:
            return None
        return _intraday(prices, ctx, minute - FIRST_BAR)

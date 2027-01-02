"""Cointegration pairs trading across futures categories.

Paper: Kim, B., Choi, H. S. and Kim, S. (2016), "A Study on Pairs Trading
Performance in Global Futures Markets", Korean Management Science Review 33(4),
1-15. doi:10.7737/kmsr.2016.33.4.001

Rules (meta.json "rules"; "t" is the current session):
1. Universe and categories: Currency (6A, 6B, 6C, 6E, 6J, 6N, 6S), Index (ES,
   NQ, YM), Interest (ZT, ZF, ZN, ZB), Energy (CL, BZ, NG, RB, HO), Metal (GC,
   SI, HG, PL, PA), Livestock (LE, HE, GF), Agriculture (ZC, ZS, ZW, ZM, ZL),
   Soft (KT, YO, CJ, TT). Only pairs whose two markets belong to different
   categories are candidates.
2. Formation: on the first session of each calendar year Y, use the daily closes
   of the two previous calendar years (Y-2 and Y-1). A market needs at least 100
   closes in each of those years. For each candidate pair, keep the dates on
   which both have a price and rescale each series to 100 on the first of these
   dates. The same scaling factor is kept through year Y. The selected pairs are
   fixed for all of year Y.
3. Hedge ratio: fit an orthogonal (total least squares) regression
   A = alpha + beta*B on the rescaled formation prices. The spread is
   e = A - alpha - beta*B. alpha and beta stay fixed during year Y. Pairs with
   beta <= 0 are discarded.
4. Cointegration test: augmented Dickey-Fuller regression with a constant and no
   trend on the formation spread, 0 to 10 lagged differences chosen by the
   Schwarz Bayesian criterion. The pair passes if the t-statistic on the lagged
   level is at or below -3.44.
5. Pair selection: for each passing pair, the maximum divergence period is the
   longest run of consecutive formation sessions with the spread on one side of
   zero. Keep pairs whose value is at most 100 sessions and select the 5 with
   the shortest (ties: the more negative ADF statistic). If fewer than 5
   qualify, trade only those.
6. Signal series: each day of year Y compute the spread of each selected pair
   and its 10-day exponential moving average m (smoothing 2/11, started at the
   beginning of the formation window). sigma is the standard deviation of the
   spread over the 504 sessions before the current session.
7. Short-spread entry: if flat in the pair, m rose on each of the three previous
   days and falls on t, and the spread on t is at least 3*sigma above zero, sell
   the spread (short A, long B).
8. Long-spread entry: if flat in the pair, m fell on each of the three previous
   days and rises on t, and the spread on t is at least 3*sigma below zero, buy
   the spread (long A, short B).
9. Reversal exit: close a long-spread position when m rose three days in a row
   and then falls; close a short-spread position when m fell three days in a row
   and then rises. An opposite position is opened the same day only if the entry
   rule, including the 3*sigma distance, is met.
10. Stop-loss: close if the spread moves against the position by at least
    1*sigma (sigma as of the entry signal) from its value at entry, taken as the
    close of the fill session. Checked on daily closes.
11. Time exit: if no other exit has occurred 30 trading sessions after the entry
    fill, close the position.
12. Position size: with d = +1 for long spread and -1 for short, the weight of A
    is d*0.04*A/sigma and the weight of B is -d*0.04*beta*B/sigma, using the
    rescaled prices and sigma on the signal day. Weights are kept unchanged until
    the position closes. Weights on the same market are added across pairs, and
    if the sum of absolute weights exceeds 2 all are scaled down to 2.
13. Timing and calendar: signals use daily closes and every order fills at the
    next session's close. Send new weights only when some position opens or
    closes; otherwise no change. At the first session of a new year, close all
    positions from the old year and start flat with the newly selected pairs.
    Idle capital earns nothing.

Implementation notes
* No state is kept between calls. Each call selects the year's pairs from the
  data before year Y and replays year Y up to the decision date. lookback = 760
  sessions always holds all of Y-2, Y-1 and Y to date.
* The stop is a close-based stop. The time exit is signalled at the close 30
  sessions after the fill session and, like every order, fills one session later.
* A pair's EMA, signals and formation statistics use the dates on which both legs
  have a price. No signal is given on other dates. If the fill session has no
  price, the last available spread is the entry value.
* The ADF lag lengths are compared on one common sample (the one 10 lags allow),
  and the t-statistic is that of the chosen model on this sample.
* A is the market listed first in the universe.
* When any position opens or closes, the whole target (the fixed weights of all
  open pairs) is sent. It is also sent if pairs should be open but nothing is
  held (the first decision of the backtest).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from engine.interface import BaseStrategy, Context

CATEGORIES = {
    "currency": ["6A", "6B", "6C", "6E", "6J", "6N", "6S"],
    "index": ["ES", "NQ", "YM"],
    "interest": ["ZT", "ZF", "ZN", "ZB"],
    "energy": ["CL", "BZ", "NG", "RB", "HO"],
    "metal": ["GC", "SI", "HG", "PL", "PA"],
    "livestock": ["LE", "HE", "GF"],
    "agriculture": ["ZC", "ZS", "ZW", "ZM", "ZL"],
    "soft": ["KT", "YO", "CJ", "TT"],
}
TICKERS = [f"{root}=F" for roots in CATEGORIES.values() for root in roots]
CATEGORY_OF = [name for name, roots in CATEGORIES.items() for _ in roots]
CANDIDATES = [
    (i, j)
    for i in range(len(TICKERS))
    for j in range(i + 1, len(TICKERS))
    if CATEGORY_OF[i] != CATEGORY_OF[j]
]

FORMATION_YEARS = 2
MIN_CLOSES_PER_YEAR = 100
MIN_COMMON_CLOSES = 50  # only guards the regressions against a near-empty overlap
BASE_LEVEL = 100.0
MAX_LAG = 10
ADF_CRITICAL = -3.44
MAX_DIVERGENCE = 100
N_PAIRS = 5
EMA_ALPHA = 2.0 / 11.0
SIGMA_WINDOW = 504
ENTRY_SIGMAS = 3.0
STOP_SIGMAS = 1.0
MAX_HOLD = 30
RISK_PER_TRADE = 0.04
MAX_GROSS = 2.0


def _longest_run(spread: np.ndarray) -> int:
    """Longest run of consecutive sessions with the spread on one side of zero."""
    above = spread > 0.0
    breaks = np.flatnonzero(above[1:] != above[:-1]) + 1
    edges = np.concatenate(([0], breaks, [len(spread)]))
    return int(np.diff(edges).max())


def _adf_t(spread: np.ndarray) -> float:
    """ADF t-statistic (constant, no trend), lag length chosen by SBC."""
    diff = np.diff(spread)
    y = diff[MAX_LAG:]
    n = len(y)
    columns = [np.ones(n), spread[MAX_LAG:-1]]
    columns += [diff[MAX_LAG - k:-k] for k in range(1, MAX_LAG + 1)]
    x = np.column_stack(columns)
    xtx = x.T @ x
    xty = x.T @ y
    yty = float(y @ y)

    best_sbc = math.inf
    best_t = math.inf
    for lags in range(MAX_LAG + 1):
        k = lags + 2
        inverse = np.linalg.pinv(xtx[:k, :k])
        coef = inverse @ xty[:k]
        ssr = yty - float(coef @ xty[:k])
        if ssr <= 0.0:
            continue
        sbc = n * math.log(ssr / n) + k * math.log(n)
        variance = ssr / (n - k) * float(inverse[1, 1])
        if sbc < best_sbc and variance > 0.0:
            best_sbc = sbc
            best_t = float(coef[1]) / math.sqrt(variance)
    return best_t


def _select_pairs(form: np.ndarray, years: np.ndarray, year: int) -> list[tuple]:
    """The pairs for ``year`` as (a, b, alpha, beta, base_a, base_b)."""
    priced = np.isfinite(form)
    eligible = np.ones(form.shape[1], dtype=bool)
    for past in (year - 2, year - 1):
        eligible &= priced[years == past].sum(axis=0) >= MIN_CLOSES_PER_YEAR

    candidates = []
    for i, j in CANDIDATES:
        if not (eligible[i] and eligible[j]):
            continue
        both = priced[:, i] & priced[:, j]
        if both.sum() < MIN_COMMON_CLOSES:
            continue
        a = form[both, i]
        b = form[both, j]
        base_a = float(a[0])
        base_b = float(b[0])
        if base_a <= 0.0 or base_b <= 0.0:
            continue
        a = a / base_a * BASE_LEVEL
        b = b / base_b * BASE_LEVEL
        dev_a = a - a.mean()
        dev_b = b - b.mean()
        sxy = float(dev_a @ dev_b)
        if sxy <= 0.0:  # the orthogonal slope would not be positive
            continue
        gap = float(dev_a @ dev_a) - float(dev_b @ dev_b)
        beta = (gap + math.sqrt(gap * gap + 4.0 * sxy * sxy)) / (2.0 * sxy)
        alpha = float(a.mean()) - beta * float(b.mean())
        spread = a - alpha - beta * b
        run = _longest_run(spread)
        if run <= MAX_DIVERGENCE:
            candidates.append((run, i, j, alpha, beta, base_a, base_b, spread))

    # Test in order of divergence period; stop once no later pair can enter the top five.
    candidates.sort(key=lambda c: c[:3])
    passed = []
    for run, i, j, alpha, beta, base_a, base_b, spread in candidates:
        if len(passed) >= N_PAIRS and run > passed[-1][0]:
            break
        t_stat = _adf_t(spread)
        if t_stat <= ADF_CRITICAL:
            passed.append((run, t_stat, i, j, alpha, beta, base_a, base_b))
    passed.sort(key=lambda c: c[:4])
    return [c[2:] for c in passed[:N_PAIRS]]


def _replay(values: np.ndarray, year_start: int, pair: tuple) -> tuple[float, float, bool]:
    """Replay one pair through year Y.

    Returns the target weights of A and B after the last session's signals, and
    whether the position changed on that session.
    """
    i, j, alpha, beta, base_a, base_b = pair
    a = values[:, i] / base_a * BASE_LEVEL
    b = values[:, j] / base_b * BASE_LEVEL
    spread = a - alpha - beta * b
    n = len(spread)
    priced = np.isfinite(spread)
    rows = np.flatnonzero(priced)

    # Turns of the EMA: three moves one way, then one the other way.
    ema = pd.Series(spread[rows]).ewm(alpha=EMA_ALPHA, adjust=False).mean().to_numpy()
    move = np.diff(ema)
    down_turn = np.zeros(n, dtype=bool)
    up_turn = np.zeros(n, dtype=bool)
    if len(rows) > 4:
        down_turn[rows[4:]] = (move[:-3] > 0) & (move[1:-2] > 0) & (move[2:-1] > 0) & (move[3:] < 0)
        up_turn[rows[4:]] = (move[:-3] < 0) & (move[1:-2] < 0) & (move[2:-1] < 0) & (move[3:] > 0)
    last_spread = pd.Series(spread).ffill().to_numpy()

    position = 0
    fill_row = 0
    entry_value = 0.0
    entry_sigma = 0.0
    weight_a = 0.0
    weight_b = 0.0
    changed = False
    for s in range(year_start, n):
        changed = False
        if position != 0 and s == fill_row:
            entry_value = float(last_spread[s])
        if not priced[s]:
            continue

        history = spread[max(0, s - SIGMA_WINDOW):s]
        history = history[np.isfinite(history)]
        sigma = float(history.std(ddof=1)) if len(history) > 1 else 0.0
        short_entry = sigma > 0.0 and bool(down_turn[s]) and spread[s] >= ENTRY_SIGMAS * sigma
        long_entry = sigma > 0.0 and bool(up_turn[s]) and spread[s] <= -ENTRY_SIGMAS * sigma

        target = position
        if position == 0:
            if short_entry:
                target = -1
            elif long_entry:
                target = 1
        else:
            adverse = -position * (spread[s] - entry_value)
            stopped = adverse >= STOP_SIGMAS * entry_sigma
            timed_out = s - fill_row >= MAX_HOLD
            reversed_ = down_turn[s] if position > 0 else up_turn[s]
            if stopped or timed_out or reversed_:
                opposite = short_entry if position > 0 else long_entry
                target = -position if opposite else 0

        if target != position:
            position = target
            changed = True
            if position == 0:
                weight_a = 0.0
                weight_b = 0.0
            else:
                fill_row = s + 1
                entry_sigma = sigma
                weight_a = position * RISK_PER_TRADE * float(a[s]) / sigma
                weight_b = -position * RISK_PER_TRADE * beta * float(b[s]) / sigma
    return weight_a, weight_b, changed


class Strategy(BaseStrategy):
    universe = TICKERS
    rebalance = "D"
    lookback = 760

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float] | None:
        year = ctx.date.year
        years = prices.index.year.to_numpy()
        keep = years >= year - FORMATION_YEARS
        years = years[keep]
        values = prices[self.universe].to_numpy(dtype=float)[keep]
        year_start = int(np.searchsorted(years, year))

        total = np.zeros(len(self.universe))
        changed = False
        for pair in _select_pairs(values[:year_start], years[:year_start], year):
            weight_a, weight_b, pair_changed = _replay(values, year_start, pair)
            total[pair[0]] += weight_a
            total[pair[1]] += weight_b
            changed = changed or pair_changed

        gross = float(np.abs(total).sum())
        if gross > MAX_GROSS:
            total = total * (MAX_GROSS * (1.0 - 1e-12) / gross)
        target = {ticker: float(w) for ticker, w in zip(self.universe, total) if w != 0.0}

        first_session_of_year = year_start == len(years) - 1
        if changed or first_session_of_year or (target and not ctx.holdings):
            return target
        return None
